from socket import AF_INET, SOCK_DGRAM, socket as skt
from lib.communication.hs_packet import HSPacket, PACKET_SIZE
from lib.ft_protocol.ft_protocol import FTProtocol
import threading
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger

MIN_TIMEOUT = 100
MAX_TIMEOUT = 1000


class Server:
    def __init__(self, address, storage_dir_path, socket, logger=NullLogger()):
        self._address = address
        self._storage_dir_path = storage_dir_path
        self._socket = socket
        self._socket.bind(address)
        self._logger = logger
        self._client_ports = {}
        self._client_ports_lock = threading.Lock()

    def start(self):
        while True:
            self._logger.log("Waiting for new connection")
            self._handle_message()

    def _handle_message(self):
        data, address = self._socket.recvfrom(PACKET_SIZE)

        with self._client_ports_lock:
            packet = self._client_ports.get(address)

        if packet is not None:
            self._logger.log(f"Forwarding handshake response to {address}")
            self._socket.sendto(packet, address)
        else:
            self._handle_new_client(data, address)

    def _handle_new_client(self, data, address):
        socket = skt(AF_INET, SOCK_DGRAM)
        wrapped_socket, logger = self._handshake(data, address, socket)

        if wrapped_socket is not None:
            self._launch_handle_request(wrapped_socket, address, logger)

    def _handshake(self, data, address, socket):
        self._logger.log(f"New connection from {address}")

        try:
            packet = HSPacket.from_bytes(data)
        except (ValueError, IndexError):
            self._logger.log("Invalid hi packet")
            return None

        socket.bind((self._address[0], 0))
        socket.connect(address)
        _, port = socket.getsockname()

        self._logger.log(f"Connected to {address[0]}:{address[1]}")

        timeout = max(min(MAX_TIMEOUT, packet.timeout), MIN_TIMEOUT)

        response_packet = HSPacket.response_packet(timeout, port).to_bytes()

        with self._client_ports_lock:
            self._client_ports[address] = response_packet

        self._logger.log("Sending response packet")
        self._socket.sendto(response_packet,
                            address)
        logger = Logger(
            self._logger.output, log_id=f"{
                self._logger.log_id} {port}")
        socket_logger = Logger(logger.output, log_id=f"{logger.log_id} SOCKET")
        wrapped_socket = packet.protocol.wrap_socket(
            socket, timeout, socket_logger)

        return wrapped_socket, logger

    def _launch_handle_request(self, wrapped_socket, address, logger):
        self._logger.log(f"Launching handler for {address}")

        threading.Thread(
            target=self._handle_request,
            args=(wrapped_socket, address, logger)
        ).start()

    def _handle_request(self, socket, address, logger=NullLogger()):
        ftp_logger = Logger(logger.output, log_id=f"{logger.log_id} FTP")

        while True:
            logger.log("Waiting for new request")

            if FTProtocol.server_handle(
                    socket, self._storage_dir_path, ftp_logger):
                break

        logger.log(f"Finished handling {address}")

        with self._client_ports_lock:
            del self._client_ports[address]
