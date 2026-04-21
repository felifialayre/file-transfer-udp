from src.ftp.packets.chunk_packet import ChunkPacket
from src.ftp.packets.first_packet import FirstPacket

CHUNK_SIZE = 1500

class FTP:
    @classmethod
    def server_handle(cls, socket, storage_path):
        packet_bytes = socket.recv()
        packet = FirstPacket.from_bytes(packet_bytes)

        path = storage_path + packet.file_path + packet.file_name

        if packet.is_download():
            FTP.send_file(socket, path)
        else:
            FTP.recv_file(socket, path)

    @classmethod
    def user_handle(cls, socket, file_path, file_name, is_download):
        packet = FirstPacket(is_download, file_path, file_name)
        socket.send(packet.to_bytes())

        path = packet.file_path + packet.file_name

        if is_download:
            FTP.recv_file(socket, path)
        else:
            FTP.send_file(socket, path)


    @classmethod
    def recv_file(cls, socket, path):
        try:
            file = open(path, "w")
        except:
            return #hay q ver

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
        except:
            return

        payload = file.read(CHUNK_SIZE-1)
        while payload:
            next_payload = file.read(CHUNK_SIZE-1)
            packet = ChunkPacket(next_payload is not None, payload)
            socket.send(packet.to_bytes())
            payload = next_payload
