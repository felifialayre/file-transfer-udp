from socket import AF_INET, SOCK_DGRAM, socket as skt
from lib.communication.hs_packet import HSPacket
from lib.ft_protocol.ft_protocol import FTProtocol
from lib.logging.logger import Logger


BUFFER_SIZE = 1024
MTU = 1500
TIMEOUT = 10


class Client:
    def __init__(self, srv_address, srv_port, socket=None):
        self._srv_address = srv_address
        self._srv_port = srv_port
        self._mtu = MTU
        self._timeout = TIMEOUT

        self._socket = socket if socket is not None else skt(
            AF_INET, SOCK_DGRAM)
        self._socket.bind(("0.0.0.0", 0))

        self._wrapped_socket = None
        self.logger = Logger(log_id="CLIENT")

    def _handshake(self, protocol):
        packet = HSPacket.hi_packet(self._mtu, self._timeout, protocol)
        self._socket.sendto(
            packet.to_bytes(),
            (self._srv_address,
             self._srv_port))

        while True:
            print("Waiting for server response")
            packet, (address, port) = self._socket.recvfrom(BUFFER_SIZE)

            if address != self._srv_address or port != self._srv_port:
                print(f"me llego un msj de un raro: {address}:{port}")
                continue

            packet = HSPacket.from_bytes(packet)
            self._config_connection(packet, protocol)
            print("Connected to server")
            return

    def _config_connection(self, packet, protocol):
        self._mtu = packet.mtu
        self._timeout = packet.timeout

        self._socket.connect((self._srv_address, packet.port))
        self._wrapped_socket = protocol.wrap_socket(
            self._socket, self._mtu, self._timeout, self.logger)
        return

    def upload(self, file_path, file_name, protocol):
        self._handle_file_operation(False, file_path, file_name, protocol)

    def download(self, file_path, file_name, protocol):
        self._handle_file_operation(True, file_path, file_name, protocol)

    def _handle_file_operation(self, is_download, file_path, file_name, protocol):
        self._handshake(protocol)
        FTProtocol.user_handle(
            self._wrapped_socket,
            file_path,
            file_name,
            is_download)
