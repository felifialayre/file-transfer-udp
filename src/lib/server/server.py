from socket import AF_INET, SOCK_DGRAM, socket as skt
from lib.communication.hs_packet import HSPacket
from lib.ft_protocol.ft_protocol import FTProtocol
import threading
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger

BUFFER_SIZE = 1024
MIN_MTU = 500
MAX_MTU = 1500
MIN_TIMEOUT = 5
MAX_TIMEOUT = 60


class Server:
    def __init__(self, address, port, storage_dir_path, logger=NullLogger()):
        self._address = address
        self._storage_dir_path = storage_dir_path
        self._socket = skt(AF_INET, SOCK_DGRAM)
        self._socket.bind((address, port))
        self._logger = logger

    def start(self):
        while True:
            self._logger.log("Waiting for new connection")
            data, address = self._socket.recvfrom(BUFFER_SIZE)
            self._handle_new_connection(data, address)

    def _handle_new_connection(self, data, address):
        self._logger.log(f"New connection from {address}")
        try:
            packet = HSPacket.from_bytes(data)
        except ValueError:
            self._logger.log("Invalid hi packet")
            return

        socket = skt(AF_INET, SOCK_DGRAM)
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
        logger = Logger(log_id=f"SERVER {port}")
        wrapped_socket = packet.protocol.wrap_socket(
            socket, mtu, timeout, logger)

        threading.Thread(
            target=self._handle_client,
            # Despues de server_handle se deberia quedar esperando por el FIN
            # del socket
            args=(wrapped_socket, self._storage_dir_path)
        ).start()

    @classmethod
    def _handle_client(cls, socket, storage_dir_path):
        FTProtocol.server_handle(socket, storage_dir_path)
        # aca tenemos que ver de cerrar el socket
