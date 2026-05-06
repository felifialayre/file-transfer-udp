from socket import socket as skt, AF_INET, SOCK_DGRAM
from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.handshake.hi_packet import PACKET_SIZE, HIPacket
from lib.reliable_data_transfer.handshake.response_packet import ResponsePacket
from lib.reliable_data_transfer.rdt_socket import RDTSocket


class RDTListener:
    def __init__(self, socket, address, logger=NullLogger()):
        self._client_ports = {}

        self._socket = socket
        self._socket.bind(address)
        logger.log_critical(f"Bound to {address}")

        self._address = address
        self._logger = logger

    def accept(self):
        while True:
            data, address = self._socket.recvfrom(PACKET_SIZE)

            try:
                packet = HIPacket.from_bytes(data)
            except (ValueError, IndexError, TypeError):
                self._logger.log_critical("Invalid HIPacket")
                continue

            port = self._client_ports.get(address)

            if port is not None:
                self._logger.log_critical(
                    f"Forwarding handshake response to {address}")
                self._socket.sendto(
                    ResponsePacket(port).to_bytes(), address)
            else:
                wrapped_socket, logger = self._handle_new_connection(
                    packet, address)
                return wrapped_socket, logger, address

    def close(self):
        self._logger.log_critical("Closing socket")
        self._socket.close()

    def _handle_new_connection(self, hi_packet, address):
        self._logger.log_info(
            f"New connection from {address} via {
                hi_packet.protocol.to_string()}")

        socket = skt(AF_INET, SOCK_DGRAM)
        socket.bind((self._address[0], 0))
        self._logger.log_info(f"Creating socket at {socket.getsockname()}")

        socket.connect(address)

        return self._handshake(hi_packet, address, socket)

    def _handshake(self, hi_packet, address, socket):
        _, port = socket.getsockname()

        response_packet = ResponsePacket(port).to_bytes()

        self._client_ports[address] = port

        self._logger.log_critical("Sending ResponsePacket")
        self._socket.sendto(response_packet,
                            address)
        logger = Logger(
            self._logger.output, f"SERVER {port}", self._logger.debug, self._logger.mode)
        socket_logger = Logger(
            logger.output,
            log_id=f"{logger.log_id} {hi_packet.protocol.to_string()} SOCKET",
            debug=self._logger.debug,
            mode=self._logger.mode)

        wrapped_socket = RDTSocket.from_protocol(
            socket, hi_packet.protocol, socket_logger)

        return wrapped_socket, logger
