from raid.config import MIRROR_PAIRS
from raid.health import DriveHealth


class RAIDStatus:
    def __init__(self):
        self.health = DriveHealth()

    def get_status(self):
        drive_status = self.health.check_all()

        failed_drives = [
            drive_id
            for drive_id, status in drive_status.items()
            if status == "OFFLINE"
        ]

        failed_pairs = 0

        for pair in MIRROR_PAIRS:
            pair_failed = all(
                drive_id in failed_drives
                for drive_id in pair
            )

            if pair_failed:
                failed_pairs += 1

        if failed_pairs > 0:
            raid_status = "FAILED"
        elif len(failed_drives) > 0:
            raid_status = "DEGRADED"
        else:
            raid_status = "HEALTHY"

        return {
            "status": raid_status,
            "drive_status": drive_status,
            "failed_drives": failed_drives,
        }