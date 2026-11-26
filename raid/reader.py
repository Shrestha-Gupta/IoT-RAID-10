from pathlib import Path
from time import perf_counter

from raid.config import MIRROR_PAIRS
from raid.mirror import MirrorManager
from raid.checksum import ChecksumManager
from raid.metadata import RAIDMetadata


class RAIDReader:
    def __init__(self):
        self.mirror = MirrorManager()
        self.checksum = ChecksumManager()
        self.metadata = RAIDMetadata()

    def read(self, filename, chunk_count):
        data_chunks = []
        read_results = []

        metadata = self.metadata.load()

        if metadata is None:
            raise IOError("RAID metadata not found")

        stored_checksums = metadata.get("checksums", {})

        for index in range(chunk_count):
            pair_index = index % len(MIRROR_PAIRS)
            pair = MIRROR_PAIRS[pair_index]

            chunk_filename = f"{filename}.chunk{index}"

            data, drive_id = self.mirror.read_from_pair(
                pair,
                chunk_filename
            )

            if data is None:
                raise IOError(
                    f"Unable to read chunk {index} "
                    f"from mirror pair {pair}"
                )

            expected_checksum = stored_checksums.get(
                chunk_filename
            )

            if expected_checksum is None:
                raise IOError(
                    f"Checksum not found for {chunk_filename}"
                )

            checksum_valid = self.checksum.verify(
                data,
                expected_checksum
            )

            if not checksum_valid:
                raise IOError(
                    f"Checksum verification failed for "
                    f"{chunk_filename}"
                )

            data_chunks.append(data)

            read_results.append({
                "chunk_index": index,
                "mirror_pair": pair,
                "drive": drive_id,
                "size": len(data),
                "checksum": expected_checksum,
                "checksum_verified": True,
            })

        return b"".join(data_chunks), read_results

    def read_from_drive(self, drive_id, filename):
        drive_path = self.mirror.drives[drive_id]
        file_path = drive_path / filename

        if not file_path.exists():
            return None

        try:
            with file_path.open("rb") as file:
                return file.read()
        except OSError:
            return None

    def failover_read(self, pair, filename):
        for drive_id in pair:
            data = self.read_from_drive(
                drive_id,
                filename
            )

            if data is not None:
                return data, drive_id

        return None, None

    def optimized_read(self, pair, filename):
        candidates = []

        for drive_id in pair:
            drive_path = self.mirror.drives[drive_id]
            file_path = drive_path / filename

            if not file_path.exists():
                continue

            start = perf_counter()

            try:
                with file_path.open("rb") as file:
                    data = file.read()

                latency = perf_counter() - start

                candidates.append({
                    "drive": drive_id,
                    "data": data,
                    "latency": latency,
                })

            except OSError:
                continue

        if not candidates:
            return None, None, {}

        selected = min(
            candidates,
            key=lambda item: item["latency"]
        )

        latencies = {
            item["drive"]: item["latency"]
            for item in candidates
        }

        return (
            selected["data"],
            selected["drive"],
            latencies,
        )