from src.lib.ft_protocol.packets.chunk_packet import ChunkPacket
from src.lib.ft_protocol.packets.info_packet import InfoPacket

CHUNK_SIZE = 1500


class FTProtocol:
    @classmethod
    def server_handle(cls, socket, storage_path):
        packet_bytes = socket.recv()
        packet = InfoPacket.from_bytes(packet_bytes)

        path = storage_path + packet.file_name

        if packet.is_download():
            print("[sv] is download")
            FTProtocol.send_file(socket, path)
        else:
            print("[sv] is not download")
            FTProtocol.recv_file(socket, path)

        print("[sv] cierro hilo de recepcion")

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
            print(f"[sv] File not found: {path}")
            return  # hay q ver

        print("[sv] abri el archivo")
        while packet_bytes := socket.recv():
            print("[sv] recibi un paquete")
            packet = ChunkPacket.from_bytes(packet_bytes)
            file.write(packet.payload)

            if not packet.more_chunks:
                file.close()
                print("[sv] termino de recibir el archivo")
                return

    @classmethod
    def send_file(cls, socket, path):
        try:
            file = open(path, "rb")
        except BaseException:
            print(f"File not found: {path}")
            return

        # -1 del header de chunk y -1 del header de saw (esto esta raro, ver como mejorar)
        payload = file.read(CHUNK_SIZE - 2)

        while payload:
            print("hay payload")
            next_payload = file.read(CHUNK_SIZE - 2)
            packet = ChunkPacket(next_payload is not None, payload)
            socket.send(packet.to_bytes())
            payload = next_payload

        print("no hay mas payload")
