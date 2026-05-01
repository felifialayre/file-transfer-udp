from lib.file_transfer_protocol.packets.chunk_packet import ChunkPacket, HEADER_SIZE
from lib.file_transfer_protocol.packets.info_packet import InfoPacket, MAX_SIZE
from lib.logging.null_logger import NullLogger

CHUNK_SIZE = 1500


class FTProtocol:
    @classmethod
    def server_handle(cls, socket, storage_path, logger=NullLogger()):
        result = socket.recv(MAX_SIZE)

        if result.is_fin():
            return True

        packet = InfoPacket.from_bytes(result.data)
        logger.log_info("Received InfoPacket")

        path = storage_path + packet.file_name

        if packet.is_download():
            return FTProtocol.send_file(socket, path, logger)
        else:
            return FTProtocol.recv_file(socket, path, logger)

    @classmethod
    def client_handle(cls, socket, file_path, file_name,
                      is_download, logger=NullLogger()):
        packet = InfoPacket(is_download, file_name)
        logger.log_info("Sending InfoPacket")
        socket.send(packet.to_bytes())

        path = file_path + file_name

        if is_download:
            return FTProtocol.recv_file(socket, path, logger)
        else:
            return FTProtocol.send_file(socket, path, logger)

    @classmethod
    def recv_file(cls, socket, path, logger=NullLogger()):
        logger.log_critical(f"Receiving file: {path}")

        try:
            file = open(path, "wb")
        except (FileNotFoundError, IOError):
            logger.log_critical(f"Invalid path: {path}")
            socket.close()
            return True

        while True:
            result = socket.recv(CHUNK_SIZE + HEADER_SIZE)

            if result.is_fin():
                file.close()
                return True

            packet = ChunkPacket.from_bytes(result.data)
            logger.log_trace(
                f"Received file chunk of size: {len(packet.payload)}")
            file.write(packet.payload)

            if not packet.more_chunks:
                logger.log_critical(f"Finished receiving file: {path}")
                file.close()
                return False

    @classmethod
    def send_file(cls, socket, path, logger=NullLogger()):
        logger.log_critical(f"Sending file: {path}")

        try:
            file = open(path, "rb")
        except (FileNotFoundError, IOError):
            logger.log_critical(f"File {path} not found")
            socket.close()
            return True

        payload = file.read(CHUNK_SIZE)

        while payload:
            next_payload = file.read(CHUNK_SIZE)
            packet = ChunkPacket(len(next_payload) > 0, payload)

            logger.log_trace(f"Sending file chunk of size: {len(payload)}")
            result = socket.send(packet.to_bytes())

            if result.is_fin():
                return True

            payload = next_payload

        file.close()
        logger.log_critical(f"Finished sending file: {path}")
        return False
