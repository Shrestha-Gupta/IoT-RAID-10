from raid.reader import RAIDReader


def main():
    print("=== OPTIMIZED RAID READ ===")

    reader = RAIDReader()

    pair = ("D", "E")
    filename = "sensor_data.chunk0"

    data, drive_id, latencies = reader.optimized_read(
        pair,
        filename
    )

    print("Selected drive:", drive_id)
    print("Data:", data)
    print("Latency:", latencies)

    expected = b"ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    if data == expected and drive_id in pair:
        print("Optimized read: PASS")
    else:
        print("Optimized read: FAIL")


if __name__ == "__main__":
    main()