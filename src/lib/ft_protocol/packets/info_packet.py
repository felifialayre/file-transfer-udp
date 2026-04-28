from dataclasses import dataclass


MAX_LEN = 255
MAX_SIZE = 2 + MAX_LEN


@dataclass
class InfoPacket:
    def __init__(self, is_download, file_name):
        self._is_download = is_download
        self.file_name = file_name

        if len(file_name) > MAX_LEN:
            raise Exception("file name too long")

    @classmethod
    def from_bytes(cls, packet_bytes):
        is_download = bool(packet_bytes[0])

        len_file_name = int(packet_bytes[1])
        file_name = packet_bytes[2:3 + len_file_name].decode()

        return InfoPacket(is_download, file_name)

    def to_bytes(self):
        file_name_bytes = self.file_name.encode()

        file_name_len = len(file_name_bytes).to_bytes(1)

        return (bytes([1 if self._is_download else 0])
                + file_name_len
                + file_name_bytes
                )

    def is_download(self):
        return self._is_download
