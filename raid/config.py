from pathlib import Path


RAID_LEVEL = 10


DRIVES = {
    "D": Path(r"D:\IoTRAID_TEST"),
    "E": Path(r"E:\IoTRAID_TEST"),
    "F": Path(r"F:\IoTRAID_TEST"),
    "G": Path(r"G:\IoTRAID_TEST"),
}


MIRROR_PAIRS = [
    ("D", "E"),
    ("F", "G"),
]


CHUNK_SIZE = 1024 * 1024


METADATA_FILE = Path("raid_metadata.json")