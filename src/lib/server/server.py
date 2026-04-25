from socket import AF_INET, SOCK_DGRAM, socket as skt
from lib.communication.hs_packet import HSPacket
from lib.ft_protocol.ft_protocol import FTProtocol
import threading
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger

HANDSHAKE_BUFFER_SIZE = 128
MIN_MTU = 500
MAX_MTU = 2000
MIN_TIMEOUT = 5
MAX_TIMEOUT = 60


class Server:
    def __init__(self, address, port, storage_dir_path,
                 socket, logger=NullLogger()):
        self._address = address
        self._storage_dir_path = storage_dir_path
        self._socket = socket
        self._socket.bind((address, port))
        self._logger = logger

    def start(self):
        while True:
            self._logger.log("Waiting for new connection")
            data, address = self._socket.recvfrom(HANDSHAKE_BUFFER_SIZE)
            socket = skt(AF_INET, SOCK_DGRAM)
            socket = self._handshake(data, address, socket)

            if socket is not None:
                self._launch_handle_request(socket)

    def _handshake(self, data, address, socket):
        self._logger.log(f"New connection from {address}")

        try:
            packet = HSPacket.from_bytes(data)
        except (ValueError, IndexError):
            self._logger.log("Invalid hi packet")
            return None

        socket.bind((self._address, 0))
        socket.connect(address)
        _, port = socket.getsockname()

        self._logger.log(f"Connected to {address[0]}:{address[1]}")

        mtu = max(min(MAX_MTU, packet.mtu), MIN_MTU)
        timeout = max(min(MAX_TIMEOUT, packet.timeout), MIN_TIMEOUT)

        self._socket.sendto(
            HSPacket.response_packet(
                mtu,
                timeout,
                port).to_bytes(),
            address)
        logger = Logger(log_id=f"{self._logger.log_id} {port}")
        wrapped_socket = packet.protocol.wrap_socket(
            socket, mtu, timeout, logger)

        return wrapped_socket

    def _launch_handle_request(self, wrapped_socket):
        threading.Thread(
            target=self._handle_request,
            # Después de server_handle se debería quedar esperando por el FIN
            # del socket
            args=(wrapped_socket, self._storage_dir_path)
        ).start()

    @classmethod
    def _handle_request(cls, socket, storage_dir_path):
        FTProtocol.server_handle(socket, storage_dir_path)
        # aca tenemos que ver de cerrar el socket
