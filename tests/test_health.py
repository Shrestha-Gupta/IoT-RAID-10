from raid.health import DriveHealth


def main():
    print("=== RAID DRIVE HEALTH TEST ===")

    health = DriveHealth()

    status = health.check_all()

    for drive_id, drive_status in status.items():
        print(f"Drive {drive_id}: {drive_status}")

    failed = health.failed_drives()

    print("Failed Drives:", failed)

    if all(value == "ONLINE" for value in status.values()):
        print("Drive health: PASS")
    else:
        print("Drive health: FAIL")


if __name__ == "__main__":
    main()