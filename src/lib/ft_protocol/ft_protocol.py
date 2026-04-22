from lib.ft_protocol.packets.chunk_packet import ChunkPacket
from lib.ft_protocol.packets.info_packet import InfoPacket

CHUNK_SIZE = 1500


class FTProtocol:
    @classmethod
    def server_handle(cls, socket, storage_path):
        packet_bytes = socket.recv()
        packet = InfoPacket.from_bytes(packet_bytes)

        path = storage_path + packet.file_path + packet.file_name

        if packet.is_download():
            FTProtocol.send_file(socket, path)
        else:
            FTProtocol.recv_file(socket, path)

    @classmethod
    def user_handle(cls, socket, file_path, file_name, is_download):
        packet = InfoPacket(is_download, file_path, file_name)
        socket.send(packet.to_bytes())

        path = packet.file_path + packet.file_name

        if is_download:
            FTProtocol.recv_file(socket, path)
        else:
            FTProtocol.send_file(socket, path)

    @classmethod
    def recv_file(cls, socket, path):
        try:
            file = open(path, "w")
        except BaseException:
            return  # hay q ver

        while packet_bytes := socket.recv(CHUNK_SIZE):
            packet = ChunkPacket.from_bytes(packet_bytes)
            file.write(packet.payload)

            if not packet.more_chunks:
                file.close()
                return

    @classmethod
    def send_file(cls, socket, packet):
        try:
            file = open(packet.file_name, "r")
        except BaseException:
            return

        payload = file.read(CHUNK_SIZE - 1)
        while payload:
            next_payload = file.read(CHUNK_SIZE - 1)
            packet = ChunkPacket(next_payload is not None, payload)
            socket.send(packet.to_bytes())
            payload = next_payload
