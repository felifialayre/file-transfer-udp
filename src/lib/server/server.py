from socket import AF_INET, SOCK_DGRAM, socket as skt
from lib.communication.response_packet import ResponsePacket
from lib.communication.hi_packet import HIPacket, PACKET_SIZE
from lib.ft_protocol.ft_protocol import FTProtocol
import threading
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger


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
            self._logger.log_critical("Waiting for new connection")
            self._handle_message()

    def _handle_message(self):
        data, address = self._socket.recvfrom(PACKET_SIZE)

        with self._client_ports_lock:
            port = self._client_ports.get(address)

        if port is not None:
            self._logger.log_critical(
                f"Forwarding handshake response to {address}")
            self._socket.sendto(ResponsePacket(port).to_bytes(), address)
        else:
            self._handle_new_client(data, address)

    def _handle_new_client(self, data, address):
        socket = skt(AF_INET, SOCK_DGRAM)
        wrapped_socket, logger = self._handshake(data, address, socket)

        if wrapped_socket is not None:
            self._launch_handle_request(wrapped_socket, address, logger)

    def _handshake(self, data, address, socket):
        self._logger.log_info(f"New connection from {address}")

        try:
            packet = HIPacket.from_bytes(data)
        except (ValueError, IndexError, TypeError):
            self._logger.log_critical("Invalid hi packet")
            return None

        socket.bind((self._address[0], 0))
        socket.connect(address)
        _, port = socket.getsockname()

        self._logger.log_critical(f"Connected to {address[0]}:{address[1]}")

        response_packet = ResponsePacket(port).to_bytes()

        with self._client_ports_lock:
            self._client_ports[address] = port

        self._logger.log_critical("Sending response packet")
        self._socket.sendto(response_packet,
                            address)
        logger = Logger(
            self._logger.output, f"{
                self._logger.log_id} {port}", self._logger.debug, self._logger.mode)
        socket_logger = Logger(
            logger.output,
            log_id=f"{
                logger.log_id} SOCKET",
            debug=self._logger.debug,
            mode=self._logger.mode)
        wrapped_socket = packet.protocol.wrap_socket(
            socket, socket_logger)

        return wrapped_socket, logger

    def _launch_handle_request(self, wrapped_socket, address, logger):
        self._logger.log_info(f"Launching handler for {address}")

        threading.Thread(
            target=self._handle_request,
            args=(wrapped_socket, address, logger)
        ).start()

    def _handle_request(self, socket, address, logger=NullLogger()):
        ftp_logger = Logger(
            logger.output, f"{
                logger.log_id} FTP", logger.debug, logger.mode)

        while True:
            logger.log_info("Waiting for new request")

            if FTProtocol.server_handle(
                    socket, self._storage_dir_path, ftp_logger):
                break

        logger.log_critical(f"Finished handling {address}")

        with self._client_ports_lock:
            del self._client_ports[address]
