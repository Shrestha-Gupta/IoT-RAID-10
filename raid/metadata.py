import json
from pathlib import Path

from raid.config import (
    RAID_LEVEL,
    DRIVES,
    MIRROR_PAIRS,
    METADATA_FILE,
)


class RAIDMetadata:
    def __init__(self, metadata_file=METADATA_FILE):
        self.metadata_file = Path(metadata_file)

    def default_metadata(self):
        return {
            "raid_level": RAID_LEVEL,
            "drives": {
                drive_id: str(path)
                for drive_id, path in DRIVES.items()
            },
            "mirror_pairs": [list(pair) for pair in MIRROR_PAIRS],
            "status": "INITIALIZING",
            "checksums": {},
        }

    def save(self, metadata):
        with self.metadata_file.open("w", encoding="utf-8") as file:
            json.dump(metadata, file, indent=4)

    def load(self):
        if not self.metadata_file.exists():
            return None

        with self.metadata_file.open("r", encoding="utf-8") as file:
            return json.load(file)

    def initialize(self):
        metadata = self.default_metadata()
        self.save(metadata)
        return metadata