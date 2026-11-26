import hashlib


class ChecksumManager:
    def calculate(self, data):
        return hashlib.sha256(data).hexdigest()

    def verify(self, data, expected_checksum):
        actual_checksum = self.calculate(data)
        return actual_checksum == expected_checksum