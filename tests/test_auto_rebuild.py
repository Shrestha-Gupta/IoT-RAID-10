from raid.rebuild_manager import RAIDRebuildManager


def main():
    print("=== RAID AUTOMATIC REBUILD TEST ===")

    manager = RAIDRebuildManager()

    failed_drive = "D"

    filenames = [
        "degraded_sensor_data.chunk0",
    ]

    result = manager.auto_rebuild(
        failed_drive,
        filenames
    )

    print("Failed Drive:", failed_drive)
    print("Rebuild Status:", result["status"])
    print("Results:", result["results"])

    if result["status"] == "REBUILD_COMPLETE":
        print("Automatic rebuild: PASS")
    else:
        print("Automatic rebuild: FAIL")


if __name__ == "__main__":
    main()