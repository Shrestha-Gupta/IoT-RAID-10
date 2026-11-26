import json

from raid.config import MIRROR_PAIRS
from raid.mirror import MirrorManager
from raid.stripe import StripeManager
from raid.checksum import ChecksumManager
from raid.metadata import RAIDMetadata


class RAIDWriter:
    def __init__(self):
        self.mirror = MirrorManager()
        self.stripe = StripeManager()
        self.checksum = ChecksumManager()
        self.metadata = RAIDMetadata()

    def write(self, filename, data):
        chunks = self.stripe.split_data(data)

        metadata = self.metadata.load()

        if metadata is None:
            metadata = self.metadata.initialize()

        if "checksums" not in metadata:
            metadata["checksums"] = {}

        results = []

        for index, chunk in enumerate(chunks):

            pair_index = index % len(MIRROR_PAIRS)
            pair = MIRROR_PAIRS[pair_index]

            chunk_filename = f"{filename}.chunk{index}"

            checksum = self.checksum.calculate(chunk)

            write_result = self.mirror.write_to_pair(
                pair,
                chunk_filename,
                chunk
            )

            metadata["checksums"][chunk_filename] = checksum

            results.append({
                "chunk_index": index,
                "mirror_pair": pair,
                "filename": chunk_filename,
                "size": len(chunk),
                "checksum": checksum,
                "result": write_result,
            })

        self.metadata.save(metadata)

        return results

    def append_sensor_record(self, record):
        """
        Store every sensor reading as a separate JSON record.

        RAID-10 logical layout:

        Record 1 -> D + E
        Record 2 -> F + G
        Record 3 -> D + E
        Record 4 -> F + G
        """

        metadata = self.metadata.load()

        if metadata is None:
            metadata = self.metadata.initialize()

        if "sensor_record_count" not in metadata:
            metadata["sensor_record_count"] = 0

        if "sensor_records" not in metadata:
            metadata["sensor_records"] = {}

        record_number = metadata["sensor_record_count"] + 1

        filename = f"sensor_record_{record_number:06d}.json"

        pair_index = (record_number - 1) % len(MIRROR_PAIRS)

        pair = MIRROR_PAIRS[pair_index]

        json_data = json.dumps(
            record,
            indent=4
        ).encode("utf-8")

        checksum = self.checksum.calculate(json_data)

        write_result = self.mirror.write_to_pair(
            pair,
            filename,
            json_data
        )

        successful_writes = [
            drive
            for drive, result in write_result.items()
            if result == "SUCCESS"
        ]

        if not successful_writes:
            raise IOError(
                f"Sensor record could not be stored in mirror pair {pair}"
            )

        metadata["sensor_record_count"] = record_number

        metadata["sensor_records"][filename] = {
            "record_number": record_number,
            "mirror_pair": list(pair),
            "checksum": checksum,
            "size": len(json_data)
        }

        self.metadata.save(metadata)

        return {
            "record_number": record_number,
            "filename": filename,
            "mirror_pair": pair,
            "checksum": checksum,
            "result": write_result
        }