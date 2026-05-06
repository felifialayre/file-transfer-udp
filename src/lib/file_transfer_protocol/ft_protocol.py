from lib.file_transfer_protocol.packets.chunk_packet import ChunkPacket
from lib.file_transfer_protocol.packets.info_packet import InfoPacket
from lib.logging.null_logger import NullLogger

CHUNK_SIZE = 1400


class FTProtocol:
    @classmethod
    def server_handle(cls, socket, storage_path, logger=NullLogger()):
        logger.log_info("Waiting for InfoPacket")
        result = socket.recv()

        if result.is_fin():
            logger.log_critical("Socket was closed. No InfoPacket received")
            return True

        packet = InfoPacket.from_bytes(result.data)
        logger.log_info("Received InfoPacket")

        path = storage_path + packet.file_name

        if packet.is_download():
            logger.log_critical(
                f"Client requested download of {
                    packet.file_name}")
            return FTProtocol._send_file(socket, path, logger)
        else:
            logger.log_critical(
                f"Client requested upload of {
                    packet.file_name}")
            return FTProtocol._recv_file(socket, path, logger)

    @classmethod
    def client_handle(cls, socket, file_path, file_name,
                      is_download, logger=NullLogger()):
        packet = InfoPacket(is_download, file_name)
        result = socket.send(packet.to_bytes())

        if result.is_fin():
            logger.log_critical("Socket was closed. No InfoPacket sent")
            return True

        logger.log_info("InfoPacket sent")

        path = file_path + file_name

        if is_download:
            return FTProtocol._recv_file(socket, path, logger)
        else:
            return FTProtocol._send_file(socket, path, logger)

    @classmethod
    def _recv_file(cls, socket, path, logger=NullLogger()):
        logger.log_info(f"Receiving file: {path}")

        try:
            file = open(path, "wb")
        except (FileNotFoundError, IOError):
            logger.log_critical(f"Invalid path: {path}. Closing socket")
            socket.close()
            return True

        chunk = 0

        while True:
            result = socket.recv()

            if result.is_fin():
                logger.log_critical(
                    "Socket was closed. File wasn't received entirely")
                file.close()
                return True

            packet = ChunkPacket.from_bytes(result.data)
            logger.log_trace(
                f"Received file chunk {chunk} of size: {len(packet.payload)}")
            file.write(packet.payload)
            chunk += 1

            if not packet.has_more_chunks():
                logger.log_info(f"Finished receiving file: {path}")
                file.close()
                return False

    @classmethod
    def _send_file(cls, socket, path, logger=NullLogger()):
        logger.log_info(f"Sending file: {path}")

        try:
            file = open(path, "rb")
        except (FileNotFoundError, IOError):
            logger.log_critical(f"Invalid path: {path}. Closing socket")
            socket.close()
            return True

        payload = file.read(CHUNK_SIZE)
        chunk = 0

        while payload:
            next_payload = file.read(CHUNK_SIZE)
            packet = ChunkPacket(len(next_payload) > 0, payload)

            logger.log_trace(
                f"Sending file chunk {chunk} of size: {
                    len(payload)}")
            result = socket.send(packet.to_bytes())
            chunk += 1

            if result.is_fin():
                logger.log_critical(
                    "Socket was closed. File wasn't sent entirely")
                file.close()
                return True

            payload = next_payload

        file.close()
        logger.log_info(f"Finished sending file: {path}")
        return False
