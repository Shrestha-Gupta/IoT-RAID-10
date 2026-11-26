from raid.rebuild import RAIDRebuilder


def main():
    print("=== RAID REBUILD TEST ===")

    rebuilder = RAIDRebuilder()

    filename = "degraded_sensor_data.chunk0"

    result = rebuilder.rebuild_file(
        "D",
        filename
    )

    print("Failed Drive:", "D")
    print("Source Drive:", "E")
    print("File:", filename)
    print("Rebuild Result:", result)

    if result:
        print("Rebuild: PASS")
    else:
        print("Rebuild: FAIL")


if __name__ == "__main__":
    main()