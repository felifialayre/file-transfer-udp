from lib.logging.logger import Logger
from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.handshake.hi_packet import HIPacket
from lib.reliable_data_transfer.handshake.response_packet import PACKET_SIZE, ResponsePacket
from socket import timeout as timeout_error


TIMEOUT = 1


class RDTSocket:
    def __init__(self, socket, logger=NullLogger()):
        self._socket = socket
        self._wrapped_socket = None
        self._logger = logger

    def connect(self, srv_address, protocol):
        packet = HIPacket(protocol)

        while True:
            self._logger.log_critical("Sending hi packet")
            self._socket.sendto(packet.to_bytes(), srv_address)

            while True:
                self._logger.log_critical("Waiting for server response")
                self._socket.settimeout(TIMEOUT)

                try:
                    packet, address = self._socket.recvfrom(PACKET_SIZE)

                    if address != srv_address:
                        self._logger.log_critical(
                            f"Message from unknown source: {address[0]}:{address[1]}")
                        continue

                    try:
                        packet = ResponsePacket.from_bytes(packet)
                    except (ValueError, IndexError, TypeError):
                        self._logger.log_critical("Invalid handshake packet")
                        continue

                    self._logger.log_critical("Received response")
                    self._config_connection(srv_address, protocol, packet)

                    return
                except timeout_error:
                    self._logger.log_critical("Timed out")
                    break
                finally:
                    self._socket.settimeout(None)

    def _config_connection(self, srv_address, protocol, packet):
        self._socket.connect((srv_address[0], packet.port))
        logger = Logger(
            self._logger.output, f"{
                self._logger.log_id} SOCKET", self._logger.debug, self._logger.mode)
        self._wrapped_socket = protocol.wrap_socket(
            self._socket, logger)

        self._logger.log_critical("Connected to server")
        return

    def send(self, data):
        if self._wrapped_socket is None:
            raise Exception("Socket not connected")
        return self._wrapped_socket.send(data)

    def recv(self, bufsize):
        if self._wrapped_socket is None:
            raise Exception("Socket not connected")
        return self._wrapped_socket.recv(bufsize)

    def close(self):
        if self._wrapped_socket is None:
            raise Exception("Socket not connected")
        return self._wrapped_socket.close()
