from raid.mirror import MirrorManager

def main():
    print("=== RAID MIRROR WRITE TEST ===")

    mirror = MirrorManager()

    pair = ("D", "E")
    filename = "mirror_test.txt"
    data = b"MIRROR_TEST_DATA"

    results = mirror.write_to_pair(pair, filename, data)

    print("Mirror Pair:", pair)
    print("Write Results:", results)

    if results["D"] == "SUCCESS" and results["E"] == "SUCCESS":
        print("Mirror write: PASS")
    else:
        print("Mirror write: FAIL")


if __name__ == "__main__":
    main()