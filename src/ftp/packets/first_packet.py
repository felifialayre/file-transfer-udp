class FirstPacket:
    def __init__(self, is_download, file_path, file_name):
        self._is_download = is_download
        self.file_path = file_path
        self.file_name = file_name

    @classmethod
    def from_bytes(cls, packet_bytes):
        is_download = bool(packet_bytes[0])

        len_file_path = int(packet_bytes[1])
        file_path = str(packet_bytes[2:3+len_file_path])

        len_file_name = int(packet_bytes[3+len_file_path])
        file_name = str(packet_bytes[4+len_file_path:5+len_file_path+len_file_name])

        return FirstPacket(is_download, file_path, file_name)

    def to_bytes(self):
        file_path_len = len(self.file_path).to_bytes(1)
        file_name_len = len(self.file_name).to_bytes(1)

        return bytes(self._is_download) + file_path_len + self.file_path + file_name_len + self.file_name

    def is_download(self):
        return self.is_download
