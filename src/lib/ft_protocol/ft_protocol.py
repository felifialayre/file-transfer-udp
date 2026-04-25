from lib.ft_protocol.packets.chunk_packet import ChunkPacket
from lib.ft_protocol.packets.info_packet import InfoPacket

CHUNK_SIZE = 1500


class FTProtocol:
    @classmethod
    def server_handle(cls, socket, storage_path):
        packet_bytes = socket.recv()
        packet = InfoPacket.from_bytes(packet_bytes)

        path = storage_path + packet.file_name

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
            file = open(path, "wb")
        except BaseException:
            return  # hay q ver

        while packet_bytes := socket.recv():
            packet = ChunkPacket.from_bytes(packet_bytes)
            file.write(packet.payload)
            if not packet.more_chunks:
                file.close()
                return

    @classmethod
    def send_file(cls, socket, path):
        try:
            file = open(path, "rb")
        except BaseException:
            return

        # -1 del header de chunk y -1 del header de saw (esto esta raro, ver como mejorar)
        payload = file.read(CHUNK_SIZE - 2)

        while payload:
            next_payload = file.read(CHUNK_SIZE - 2)
            packet = ChunkPacket(len(next_payload) > 0, payload)
            socket.send(packet.to_bytes())
            payload = next_payload
