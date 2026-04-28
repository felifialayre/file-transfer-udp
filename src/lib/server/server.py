from socket import AF_INET, SOCK_DGRAM, socket as skt
from lib.communication.hs_packet import HSPacket
from lib.ft_protocol.ft_protocol import FTProtocol
import threading
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger

HANDSHAKE_BUFFER_SIZE = 128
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
        self._client_ports = {}
        self._client_ports_lock = threading.Lock()

    def start(self):
        while True:
            self._logger.log("Waiting for new connection")
            data, address = self._socket.recvfrom(HANDSHAKE_BUFFER_SIZE)
            with self._client_ports_lock:
                packet = self._client_ports.get(address)

            if packet is not None:
                self._logger.log(f"Forwarding handshake response to {address}")
                self._socket.sendto(packet, address)
            else:
                socket = skt(AF_INET, SOCK_DGRAM)
                socket = self._handshake(data, address, socket)

                if socket is not None:
                    self._launch_handle_request(socket, address)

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

        timeout = max(min(MAX_TIMEOUT, packet.timeout), MIN_TIMEOUT)

        response_packet =  HSPacket.response_packet(timeout, port).to_bytes()

        with self._client_ports_lock:
            self._client_ports[address] = response_packet


        self._socket.sendto(response_packet,
            address)
        logger = Logger(log_id=f"{self._logger.log_id} {port}")
        wrapped_socket = packet.protocol.wrap_socket(socket, timeout, logger)

        return wrapped_socket

    def _launch_handle_request(self, wrapped_socket, address):
        threading.Thread(
            target=self._handle_request,
            args=(wrapped_socket, address)
        ).start()

    #hace falta un while?
    def _handle_request(self, socket, address):
        try:
            while True:
                result = socket.recv(HANDSHAKE_BUFFER_SIZE) #NACHO fijate que poner aca

                if not result.is_fin():
                    if FTProtocol.server_handle(socket, self._storage_dir_path, result.data):
                        break
                else:
                    break
        finally:
            with self._client_ports_lock:
                del self._client_ports[address]