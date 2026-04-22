from socket import AF_INET, SOCK_DGRAM, socket as skt
from lib.communication.hs_packet import HSPacket
from lib.ft_protocol.ft_protocol import FTProtocol


BUFFER_SIZE = 1024
MTU = 1500
TIMEOUT = 10


class Client:
    def __init__(self, srv_address, srv_port, file_path,
                 file_name, protocol, socket=None):
        self._srv_address = srv_address
        self._srv_port = srv_port
        self._file_path = file_path
        self._file_name = file_name
        self._protocol = protocol
        self._mtu = MTU
        self._timeout = TIMEOUT

        self._socket = socket if socket is not None else skt(
            AF_INET, SOCK_DGRAM)
        self._socket.bind(("0.0.0.0", 0))

        self._wrapped_socket = None

    def handshake(self):
        packet = HSPacket.hi_packet(self._mtu, self._timeout, self._protocol)
        self._socket.sendto(
            packet.to_bytes(),
            (self._srv_address,
             self._srv_port))

        while True:
            packet, (address, port) = self._socket.recvfrom(BUFFER_SIZE)

            if address != self._srv_address or port != self._srv_port:
                continue

            packet = HSPacket.from_bytes(packet)
            self.config_connection(packet)
            return

    def config_connection(self, packet):
        self._mtu = packet.mtu
        self._timeout = packet.timeout

        self._socket.connect((self._srv_address, packet.port))
        self._wrapped_socket = self._protocol.wrap_socket(
            self._socket, self._mtu, self._timeout)
        return

    def upload(self):
        FTProtocol.user_handle(
            self._wrapped_socket,
            self._file_path,
            self._file_name,
            True)

    def download(self):
        FTProtocol.user_handle(
            self._wrapped_socket,
            self._file_path,
            self._file_name,
            False)
