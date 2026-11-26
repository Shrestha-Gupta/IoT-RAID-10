from pathlib import Path

from raid.config import MIRROR_PAIRS, DRIVES


class RAIDRebuilder:
    def __init__(self):
        self.drives = {
            drive_id: Path(path)
            for drive_id, path in DRIVES.items()
        }

    def get_mirror_partner(self, drive_id):
        for pair in MIRROR_PAIRS:
            if drive_id in pair:
                if pair[0] == drive_id:
                    return pair[1]
                return pair[0]

        return None

    def rebuild_file(self, failed_drive, filename):
        if failed_drive not in self.drives:
            return False

        source_drive = self.get_mirror_partner(failed_drive)

        if source_drive is None:
            return False

        source_file = self.drives[source_drive] / filename
        target_file = self.drives[failed_drive] / filename

        if not source_file.exists():
            return False

        if not self.drives[failed_drive].exists():
            return False

        try:
            with source_file.open("rb") as source:
                data = source.read()

            with target_file.open("wb") as target:
                target.write(data)

            return True

        except OSError:
            return False