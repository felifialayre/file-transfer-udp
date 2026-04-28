from dataclasses import dataclass


MAX_LEN = 255
MAX_SIZE = 3 + MAX_LEN * 2


@dataclass
class InfoPacket:
    def __init__(self, is_download, file_path, file_name):
        self._is_download = is_download
        self.file_path = file_path
        self.file_name = file_name

        if len(file_path) > MAX_LEN:
            raise Exception("file path too long")

        if len(file_name) > MAX_LEN:
            raise Exception("file name too long")

    @classmethod
    def from_bytes(cls, packet_bytes):
        is_download = bool(packet_bytes[0])

        len_file_path = int(packet_bytes[1])
        file_path = packet_bytes[2:2 + len_file_path].decode()

        len_file_name = int(packet_bytes[2 + len_file_path])
        file_name = packet_bytes[3 + len_file_path:4 +
                                 len_file_path + len_file_name].decode()

        return InfoPacket(is_download, file_path, file_name)

    def to_bytes(self):
        file_path_bytes = self.file_path.encode()
        file_name_bytes = self.file_name.encode()

        file_path_len = len(file_path_bytes).to_bytes(1)
        file_name_len = len(file_name_bytes).to_bytes(1)

        return (bytes([1 if self._is_download else 0])
                + file_path_len
                + file_path_bytes
                + file_name_len
                + file_name_bytes
                )

    def is_download(self):
        return self._is_download
