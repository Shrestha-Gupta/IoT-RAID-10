from raid.writer import RAIDWriter


def main():
    print("=== RAID 10 WRITE TEST ===")

    writer = RAIDWriter()

    data = b"ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    results = writer.write(
        "sensor_data",
        data
    )

    for result in results:
        print(result)

    if all(
        all(status == "SUCCESS" for status in result["result"].values())
        for result in results
    ):
        print("RAID 10 write: PASS")
    else:
        print("RAID 10 write: FAIL")


if __name__ == "__main__":
    main()