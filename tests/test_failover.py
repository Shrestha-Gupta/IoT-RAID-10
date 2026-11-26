from raid.reader import RAIDReader


def main():
    print("=== RAID FAILOVER TEST ===")

    reader = RAIDReader()

    pair = ("D", "E")
    filename = "sensor_data.chunk0"

    data, drive_id = reader.failover_read(
        pair,
        filename
    )

    print("Mirror Pair:", pair)
    print("Selected Drive:", drive_id)
    print("Data:", data)

    if data == b"ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        print("Failover read: PASS")
    else:
        print("Failover read: FAIL")


if __name__ == "__main__":
    main()