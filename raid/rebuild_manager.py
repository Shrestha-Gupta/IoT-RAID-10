from raid.health import DriveHealth
from raid.rebuild import RAIDRebuilder


class RAIDRebuildManager:
    def __init__(self):
        self.health = DriveHealth()
        self.rebuilder = RAIDRebuilder()

    def rebuild_drive(self, failed_drive, filenames):
        results = {}

        for filename in filenames:
            result = self.rebuilder.rebuild_file(
                failed_drive,
                filename
            )

            results[filename] = result

        return results

    def auto_rebuild(self, failed_drive, filenames):
        drive_status = self.health.check_drive(failed_drive)

        if drive_status != "ONLINE":
            return {
                "status": "WAITING",
                "drive": failed_drive,
                "message": "Failed drive is still offline",
                "results": {},
            }

        results = self.rebuild_drive(
            failed_drive,
            filenames
        )

        if all(results.values()):
            status = "REBUILD_COMPLETE"
        else:
            status = "REBUILD_PARTIAL"

        return {
            "status": status,
            "drive": failed_drive,
            "results": results,
        }