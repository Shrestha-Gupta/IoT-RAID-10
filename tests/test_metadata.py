from raid.metadata import RAIDMetadata


def main():
    print("=== RAID METADATA TEST ===")

    metadata_manager = RAIDMetadata()

    metadata = metadata_manager.initialize()

    print("RAID Level:", metadata["raid_level"])
    print("Drives:", metadata["drives"])
    print("Mirror Pairs:", metadata["mirror_pairs"])
    print("Status:", metadata["status"])

    loaded_metadata = metadata_manager.load()

    print("Metadata Reload:", loaded_metadata is not None)

    if loaded_metadata == metadata:
        print("Metadata verification: PASS")
    else:
        print("Metadata verification: FAIL")


if __name__ == "__main__":
    main()