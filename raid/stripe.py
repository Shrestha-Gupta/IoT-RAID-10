from raid.config import CHUNK_SIZE


class StripeManager:
    def __init__(self, chunk_size=CHUNK_SIZE):
        self.chunk_size = chunk_size

    def split_data(self, data):
        chunks = []

        for start in range(0, len(data), self.chunk_size):
            chunks.append(data[start:start + self.chunk_size])

        return chunks

    def get_drive_for_chunk(self, chunk_index, drives):
        return drives[chunk_index % len(drives)]

    def create_stripe_map(self, data, drives):
        chunks = self.split_data(data)

        stripe_map = []

        for index, chunk in enumerate(chunks):
            drive_id = self.get_drive_for_chunk(index, drives)

            stripe_map.append({
                "chunk_index": index,
                "drive": drive_id,
                "size": len(chunk),
            })

        return stripe_map