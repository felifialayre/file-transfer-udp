from lib.communication.hi_packet import HIPacket
from lib.communication.response_packet import ResponsePacket, PACKET_SIZE
from lib.ft_protocol.ft_protocol import FTProtocol
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger
from socket import timeout as timeout_error

TIMEOUT = 1


class Client:
    def __init__(self, srv_address, socket, logger=NullLogger()):
        self._srv_address = srv_address

        self._socket = socket
        self._socket.bind(("0.0.0.0", 0))

        logger.log_critical(f"Bound to {self._socket.getsockname()}")

        self._wrapped_socket = None
        self._logger = logger

    def _handshake(self, protocol):
        packet = HIPacket(protocol)

        while True:
            self._logger.log_critical("Sending hi packet")
            self._socket.sendto(packet.to_bytes(), self._srv_address)

            while True:
                self._logger.log_critical("Waiting for server response")
                self._socket.settimeout(TIMEOUT)

                try:
                    packet, address = self._socket.recvfrom(PACKET_SIZE)

                    if address != self._srv_address:
                        self._logger.log_critical(
                            f"Message from unknown source: {address[0]}:{address[1]}")
                        continue

                    try:
                        packet = ResponsePacket.from_bytes(packet)
                    except (ValueError, IndexError, TypeError):
                        self._logger.log_critical("Invalid handshake packet")
                        continue

                    self._logger.log_critical("Received response")
                    self._config_connection(packet, protocol)

                    return
                except timeout_error:
                    self._logger.log_critical("Timed out")
                    break
                finally:
                    self._socket.settimeout(None)

    def _config_connection(self, packet, protocol):
        self._socket.connect((self._srv_address[0], packet.port))
        logger = Logger(
            self._logger.output, f"{
                self._logger.log_id} SOCKET", self._logger.debug, self._logger.mode)
        self._wrapped_socket = protocol.wrap_socket(
            self._socket, logger)

        self._logger.log_critical("Connected to server")
        return

    def upload(self, file_path, file_name, protocol):
        self._handle_file_operation(False, file_path, file_name, protocol)

    def download(self, file_path, file_name, protocol):
        self._handle_file_operation(True, file_path, file_name, protocol)

    def _handle_file_operation(
            self, is_download, file_path, file_name, protocol):
        self._handshake(protocol)

        logger = Logger(
            self._logger.output, f"{
                self._logger.log_id} FTP", self._logger.debug, self._logger.mode)

        if FTProtocol.client_handle(
                self._wrapped_socket,
                file_path,
                file_name,
                is_download,
                logger):
            return

        self._wrapped_socket.close()
