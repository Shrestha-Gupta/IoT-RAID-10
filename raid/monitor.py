from pathlib import Path
from threading import Event, Thread, Lock
from time import perf_counter

from raid.config import DRIVES, MIRROR_PAIRS
from raid.health import DriveHealth
from raid.checksum import ChecksumManager


class RAIDMonitor:
    def __init__(self, interval=2.0, io_lock=None):
        self.interval = interval
        self.health = DriveHealth()
        self.checksum = ChecksumManager()

        self.stop_event = Event()
        self.thread = None

        self.io_lock = io_lock or Lock()
        self.previous_status = self.health.check_all()

    def _mirror_partner(self, drive_id):
        for pair in MIRROR_PAIRS:
            if drive_id in pair:
                return pair[1] if pair[0] == drive_id else pair[0]
        return None

    def _raid_state(self, status):
        for pair in MIRROR_PAIRS:
            if all(status[drive_id] == "OFFLINE" for drive_id in pair):
                return "FAILED"

        if any(state == "OFFLINE" for state in status.values()):
            return "DEGRADED"

        return "HEALTHY"

    def _print_status(self, status):
        print("[RAID MONITOR]")
        for drive_id in ("D", "E", "F", "G"):
            print(f"{drive_id} : {status[drive_id]}")
        print("RAID :", self._raid_state(status))

    def _files_for_rebuild(self, source_drive):
        source_path = Path(DRIVES[source_drive])

        if not source_path.exists() or not source_path.is_dir():
            return []

        return [
            path
            for path in source_path.iterdir()
            if path.is_file()
        ]

    def _verify_sha256(self, source_file, target_file):
        try:
            source_data = source_file.read_bytes()
            target_data = target_file.read_bytes()
        except OSError:
            return False

        source_hash = self.checksum.calculate(source_data)
        target_hash = self.checksum.calculate(target_data)

        return source_hash == target_hash

    def _rebuild_drive(self, failed_drive):
        source_drive = self._mirror_partner(failed_drive)

        if source_drive is None:
            return

        source_path = Path(DRIVES[source_drive])
        target_path = Path(DRIVES[failed_drive])

        print()
        print("=" * 60)
        print("[REBUILDING]")
        print("Source :", source_drive)
        print("Target :", failed_drive)
        print("=" * 60)

        if not source_path.exists() or not source_path.is_dir():
            print("[REBUILD FAILED] Source drive unavailable")
            return

        if not target_path.exists() or not target_path.is_dir():
            print("[REBUILD FAILED] Target drive unavailable")
            return

        files = self._files_for_rebuild(source_drive)

        total = len(files)
        restored = 0
        verified = 0

        rebuild_start = perf_counter()

        with self.io_lock:
            for index, source_file in enumerate(files, start=1):
                target_file = target_path / source_file.name
                file_start = perf_counter()

                try:
                    data = source_file.read_bytes()
                    target_file.write_bytes(data)

                    restored += 1

                    if self._verify_sha256(source_file, target_file):
                        verified += 1
                        verification = "SHA-256 OK"
                    else:
                        verification = "SHA-256 FAILED"

                except OSError as error:
                    verification = f"FAILED: {error}"

                file_latency = (perf_counter() - file_start) * 1000

                print(
                    f"Restoring {index}/{total}: "
                    f"{source_file.name} | "
                    f"{verification} | "
                    f"{file_latency:.3f} ms"
                )

        rebuild_latency = (perf_counter() - rebuild_start) * 1000

        print()

        if restored == total and verified == total:
            print("[REBUILD COMPLETE]")
            print("Files Restored :", restored)
            print("SHA-256 : VERIFIED")
            print(f"Rebuild Latency : {rebuild_latency:.3f} ms")
            print(f"Drive {failed_drive} : RESYNCHRONIZED")
        else:
            print("[REBUILD PARTIAL]")
            print(f"Files Restored : {restored}/{total}")
            print(f"SHA-256 Verified : {verified}/{total}")
            print(f"Rebuild Latency : {rebuild_latency:.3f} ms")

    def _measure_drive_latency(self, drive_id):
        drive_path = Path(DRIVES[drive_id])

        if not drive_path.exists() or not drive_path.is_dir():
            return None

        files = [
            path for path in drive_path.iterdir()
            if path.is_file()
        ]

        if not files:
            return None

        test_file = max(
            files,
            key=lambda path: path.stat().st_mtime_ns
        )

        start = perf_counter()

        try:
            test_file.read_bytes()
        except OSError:
            return None

        return (perf_counter() - start) * 1000

    def print_latency(self, status):
        for pair in MIRROR_PAIRS:
            measurements = {}

            for drive_id in pair:
                if status[drive_id] == "ONLINE":
                    latency = self._measure_drive_latency(drive_id)

                    if latency is not None:
                        measurements[drive_id] = latency

            if not measurements:
                continue

            selected = min(
                measurements,
                key=measurements.get
            )

            print()
            print("[RAID LATENCY]")

            for drive_id in pair:
                if drive_id in measurements:
                    print(
                        f"{drive_id} : "
                        f"{measurements[drive_id]:.3f} ms"
                    )
                else:
                    print(f"{drive_id} : OFFLINE")

            print("Selected :", selected)

    def check_once(self):
        current_status = self.health.check_all()

        for drive_id, current_state in current_status.items():
            previous_state = self.previous_status.get(drive_id)

            if (
                previous_state == "ONLINE"
                and current_state == "OFFLINE"
            ):
                partner = self._mirror_partner(drive_id)

                print()
                print("=" * 60)
                print("[DRIVE FAILURE DETECTED]")
                print(f"Drive {drive_id} : OFFLINE")
                print("Mirror Partner :", partner)
                print("RAID Status : DEGRADED")
                print("=" * 60)

            elif (
                previous_state == "OFFLINE"
                and current_state == "ONLINE"
            ):
                partner = self._mirror_partner(drive_id)

                print()
                print("=" * 60)
                print("[DRIVE RECOVERY DETECTED]")
                print(f"Drive {drive_id} : ONLINE")
                print("Previous Status : OFFLINE")
                print("Mirror Partner :", partner)
                print("=" * 60)

                self._rebuild_drive(drive_id)

        self.print_latency(current_status)
        self.previous_status = current_status

    def run(self):
        self._print_status(self.previous_status)

        while not self.stop_event.wait(self.interval):
            try:
                self.check_once()
            except Exception as error:
                print("[RAID MONITOR ERROR]", error)

    def start(self):
        if self.thread and self.thread.is_alive():
            return

        self.stop_event.clear()

        self.thread = Thread(
            target=self.run,
            daemon=True
        )

        self.thread.start()

    def stop(self):
        self.stop_event.set()

        if self.thread:
            self.thread.join(timeout=2)