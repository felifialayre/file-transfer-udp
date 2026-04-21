from socket import AF_INET, SOCK_DGRAM, socket as skt
from src.communication.hs_packet import HSPacket
from src.rdt_protocols.protocol import Protocol
from src.ftp.ftp import FTP
import threading


BUFFER_SIZE = 1024
MIN_MTU = 500
MAX_MTU = 1500
MIN_TIMEOUT = 5
MAX_TIMEOUT = 60

class Server:
    def __init__(self, address, port, storage_dir_path):
        self._address = address
        self._storage_dir_path = storage_dir_path
        self._socket = skt(AF_INET, SOCK_DGRAM)
        self._socket.bind((address, port))

    def start(self):
        while True:
             data, address = self._socket.recvfrom(BUFFER_SIZE)
             self.handle_new_connection(data, address)

    def handle_new_connection(self, data, address):
        try:
            packet = HSPacket.from_bytes(data)
        except ValueError:
            return

        socket = skt(AF_INET, SOCK_DGRAM)
        socket.bind((self._address, 0))
        socket.connect(address)
        _, port = socket.getsockname()

        mtu = max(min(MAX_MTU, packet.mtu), MIN_MTU)
        timeout = max(min(MAX_TIMEOUT, packet.timeout), MIN_TIMEOUT)

        socket.send(HSPacket.response_packet(mtu, timeout, port).to_bytes())
        wrapped_socket = packet.protocol.wrap_socket(socket, mtu, timeout)

        threading.Thread(
            target=FTP.server_handle,
            args=(wrapped_socket, self._storage_dir_path)
        ).start()
