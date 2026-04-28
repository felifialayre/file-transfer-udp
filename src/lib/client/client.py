from lib.communication.hs_packet import HSPacket, PACKET_SIZE
from lib.ft_protocol.ft_protocol import FTProtocol
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger
from socket import timeout as timeout_error

TIMEOUT_MS = 70


class Client:
    def __init__(self, srv_address, socket, logger=NullLogger()):
        self._srv_address = srv_address
        self._timeout_ms = TIMEOUT_MS

        self._socket = socket
        self._socket.bind(("0.0.0.0", 0))

        logger.log(f"Binded to {self._socket.getsockname()}")

        self._wrapped_socket = None
        self._logger = logger

    def _handshake(self, protocol):
        packet = HSPacket.hi_packet(self._timeout_ms, protocol)

        while True:
            self._logger.log("Sending hi packet")

            try:
                self._socket.sendto(packet.to_bytes(), self._srv_address)
            except Exception as e:
                self._logger.log(e)
                continue

            while True:
                self._logger.log("Waiting for server response")
                self._socket.settimeout(self._timeout_ms/1000)

                try:
                    packet, address = self._socket.recvfrom(PACKET_SIZE)

                    if address != self._srv_address:
                        self._logger.log(
                            f"Message from unknown source: {address[0]}:{address[1]}")
                        continue

                    try:
                        packet = HSPacket.from_bytes(packet)
                    except (ValueError, IndexError):
                        self._logger.log("Invalid handshake packet")
                        continue

                    self._logger.log("Received response")
                    self._config_connection(packet, protocol)

                    return
                except timeout_error:
                    self._logger.log("Timed out")
                    break
                finally:
                    self._socket.settimeout(None)

    def _config_connection(self, packet, protocol):
        self._timeout = packet.timeout

        self._socket.connect((self._srv_address[0], packet.port))
        logger = Logger(
            self._logger.output, log_id=f"{
                self._logger.log_id} SOCKET")
        self._wrapped_socket = protocol.wrap_socket(
            self._socket, self._timeout, logger)

        self._logger.log("Connected to server")

        return

    def upload(self, file_path, file_name, protocol):
        self._handle_file_operation(False, file_path, file_name, protocol)

    def download(self, file_path, file_name, protocol):
        self._handle_file_operation(True, file_path, file_name, protocol)

    def _handle_file_operation(
            self, is_download, file_path, file_name, protocol):
        self._handshake(protocol)

        logger = Logger(
            self._logger.output, log_id=f"{
                self._logger.log_id} FTP")

        if FTProtocol.user_handle(
                self._wrapped_socket,
                file_path,
                file_name,
                is_download,
                logger):
            return

        self._wrapped_socket.close()
