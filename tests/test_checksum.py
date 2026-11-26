from raid.checksum import ChecksumManager


def main():
    print("=== RAID SHA-256 CHECKSUM TEST ===")

    checksum = ChecksumManager()

    data = b"DATA_WRITTEN_DURING_DEGRADED_MODE"

    calculated = checksum.calculate(data)

    print("SHA-256:", calculated)

    if checksum.verify(data, calculated):
        print("Checksum verification: PASS")
    else:
        print("Checksum verification: FAIL")

    modified_data = b"DATA_WRITTEN_DURING_DEGRADED_MODIFIED"

    if not checksum.verify(modified_data, calculated):
        print("Tamper detection: PASS")
    else:
        print("Tamper detection: FAIL")


if __name__ == "__main__":
    main()