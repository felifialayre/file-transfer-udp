from socket import AF_INET, SOCK_DGRAM, socket as skt
from src.communication.hs_packet import HSPacket

BUFFER_SIZE = 1024
MTU = 1500

class Server:
    def __init__(self, address, port, storage_dir_path):
        self._address = address
        self._storage_dir_path = storage_dir_path
        self._socket = skt(AF_INET, SOCK_DGRAM)
        self._socket.bind((address, port))

    def start(self):
        for (data, address) in self._socket.recvfrom(BUFFER_SIZE):
             self.handle(data, address)

    def handle(self, data, address):
        try:
            packet = HSPacket.from_bytes(data)
        except ValueError:
            return

        socket = skt(AF_INET, SOCK_DGRAM)
        socket.bind((self._address, 0))
        socket.connect(address)
        _, port = socket.getsockname()

        socket.send(HSPacket.response_packet(min(MTU, packet.mtu), port))

