from lib.ft_protocol.packets.chunk_packet import ChunkPacket
from lib.ft_protocol.packets.info_packet import InfoPacket

CHUNK_SIZE = 1500
HEADER_SIZE = 1

class FTProtocol:
    @classmethod
    def server_handle(cls, socket, storage_path, first_packet_bytes):
        packet = InfoPacket.from_bytes(first_packet_bytes)

        path = storage_path + packet.file_name

        if packet.is_download():
            return FTProtocol.send_file(socket, path)
        else:
            return FTProtocol.recv_file(socket, path)

    @classmethod
    def user_handle(cls, socket, file_path, file_name, is_download):
        packet = InfoPacket(is_download, file_path, file_name)
        socket.send(packet.to_bytes())

        path = packet.file_path + packet.file_name

        if is_download:
            return FTProtocol.recv_file(socket, path)
        else:
            return FTProtocol.send_file(socket, path)

    @classmethod
    def recv_file(cls, socket, path):
        try:
            file = open(path, "wb")
        except (FileNotFoundError, IOError):
            return False # hay que ver

        while True:
            result = socket.recv(CHUNK_SIZE + HEADER_SIZE)

            if result.is_fin():
                file.close()
                return True

            packet = ChunkPacket.from_bytes(result.data)
            file.write(packet.payload)

            if not packet.more_chunks:
                file.close()
                return False

    @classmethod
    def send_file(cls, socket, path):
        try:
            file = open(path, "rb")
        except (FileNotFoundError, IOError):
            return False # hay que ver

        payload = file.read(CHUNK_SIZE)

        while payload:
            next_payload = file.read(CHUNK_SIZE)
            packet = ChunkPacket(len(next_payload) > 0, payload)

            result = socket.send(packet.to_bytes())

            if result.is_fin():
                return True

            payload = next_payload
        return False
