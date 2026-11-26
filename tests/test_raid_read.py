from raid.reader import RAIDReader


def main():
    print("=== RAID 10 READ TEST ===")

    reader = RAIDReader()

    data, results = reader.read(
        "sensor_data",
        1
    )

    print("Read Data:", data)

    for result in results:
        print(result)

    expected = b"ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    if data == expected:
        print("RAID 10 read: PASS")
    else:
        print("RAID 10 read: FAIL")


if __name__ == "__main__":
    main()