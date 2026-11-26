from raid.config import DRIVES


class DriveHealth:
    def __init__(self):
        self.drives = DRIVES

    def check_drive(self, drive_id):
        drive_path = self.drives[drive_id]

        if drive_path.exists() and drive_path.is_dir():
            return "ONLINE"

        return "OFFLINE"

    def check_all(self):
        return {
            drive_id: self.check_drive(drive_id)
            for drive_id in self.drives
        }

    def failed_drives(self):
        health = self.check_all()

        return [
            drive_id
            for drive_id, status in health.items()
            if status == "OFFLINE"
        ]