from lib.communication.hs_packet import HSPacket
from lib.ft_protocol.ft_protocol import FTProtocol
from lib.logging.null_logger import NullLogger

HANDSHAKE_BUFFER_SIZE = 128
MTU = 1500
TIMEOUT = 10


class Client:
    def __init__(self, srv_address, srv_port, socket, logger=NullLogger()):
        self._srv_address = srv_address
        self._srv_port = srv_port
        self._mtu = MTU
        self._timeout = TIMEOUT

        self._socket = socket
        self._socket.bind(("0.0.0.0", 0))

        self._wrapped_socket = None
        self._logger = logger

    def _handshake(self, protocol):
        packet = HSPacket.hi_packet(self._mtu, self._timeout, protocol)
        self._socket.sendto(
            packet.to_bytes(),
            (self._srv_address,
             self._srv_port))

        while True:
            self._logger.log("Waiting for server response")

            packet, (address, port) = self._socket.recvfrom(
                HANDSHAKE_BUFFER_SIZE)

            if address != self._srv_address or port != self._srv_port:
                self._logger.log(
                    f"Message from unknown source: {address}:{port}")
                continue

            try:
                packet = HSPacket.from_bytes(packet)
            except (ValueError, IndexError):
                self._logger.log("Invalid handshake packet")
                continue

            self._logger.log("Received response")
            self._config_connection(packet, protocol)

            return

    def _config_connection(self, packet, protocol):
        self._mtu = packet.mtu
        self._timeout = packet.timeout

        self._socket.connect((self._srv_address, packet.port))
        self._wrapped_socket = protocol.wrap_socket(
            self._socket, self._mtu, self._timeout, self._logger)

        self._logger.log("Connected to server")

        return

    def upload(self, file_path, file_name, protocol):
        self._handle_file_operation(False, file_path, file_name, protocol)

    def download(self, file_path, file_name, protocol):
        self._handle_file_operation(True, file_path, file_name, protocol)

    def _handle_file_operation(
            self, is_download, file_path, file_name, protocol):
        self._handshake(protocol)
        FTProtocol.user_handle(
            self._wrapped_socket,
            file_path,
            file_name,
            is_download)
