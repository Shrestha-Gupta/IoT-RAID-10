from raid.writer import RAIDWriter


def main():
    print("=== RAID DEGRADED WRITE TEST ===")

    writer = RAIDWriter()

    data = b"DATA_WRITTEN_DURING_DEGRADED_MODE"

    results = writer.write(
        "degraded_sensor_data",
        data
    )

    for result in results:
        print(result)

    first_result = results[0]["result"]

    print("D:", first_result["D"])
    print("E:", first_result["E"])

    if (
        first_result["D"] == "OFFLINE"
        and first_result["E"] == "SUCCESS"
    ):
        print("Degraded write: PASS")
    else:
        print("Degraded write: FAIL")


if __name__ == "__main__":
    main()