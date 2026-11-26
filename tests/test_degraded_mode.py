from raid.status import RAIDStatus


def main():
    print("=== RAID DEGRADED MODE TEST ===")

    raid_status = RAIDStatus()

    result = raid_status.get_status()

    print("RAID Status:", result["status"])
    print("Drive Status:", result["drive_status"])
    print("Failed Drives:", result["failed_drives"])

    if (
        result["status"] == "DEGRADED"
        and result["failed_drives"] == ["D"]
    ):
        print("RAID degraded mode detection: PASS")
    else:
        print("RAID degraded mode detection: FAIL")


if __name__ == "__main__":
    main()