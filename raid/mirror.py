from pathlib import Path

from raid.config import DRIVES, MIRROR_PAIRS


class MirrorManager:
    def __init__(self):
        self.drives = {
            drive_id: Path(path)
            for drive_id, path in DRIVES.items()
        }

    def get_mirror_pair(self, drive_id):
        for pair in MIRROR_PAIRS:
            if drive_id in pair:
                return pair
        return None

    def get_available_members(self, pair):
        available = []

        for drive_id in pair:
            drive_path = self.drives[drive_id]

            if drive_path.exists() and drive_path.is_dir():
                available.append(drive_id)

        return available

    def write_to_pair(self, pair, filename, data):
        results = {}

        for drive_id in pair:
            drive_path = self.drives[drive_id]

            if not drive_path.exists() or not drive_path.is_dir():
                results[drive_id] = "OFFLINE"
                continue

            file_path = drive_path / filename

            try:
                with file_path.open("wb") as file:
                    file.write(data)

                results[drive_id] = "SUCCESS"

            except OSError:
                results[drive_id] = "FAILED"

        return results

    def read_from_pair(self, pair, filename):
        for drive_id in pair:
            drive_path = self.drives[drive_id]

            if not drive_path.exists() or not drive_path.is_dir():
                continue

            file_path = drive_path / filename

            if not file_path.exists():
                continue

            try:
                with file_path.open("rb") as file:
                    return file.read(), drive_id
            except OSError:
                continue

        return None, None