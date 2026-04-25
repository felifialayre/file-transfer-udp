from lib.logging.null_logger import NullLogger
from lib.stop_and_wait.saw_packet import SAWPacket, HEADER_SIZE
from socket import timeout as timeout_error

DEFAULT_TIMEOUT = 30


class SAWSocket:
    def __init__(self, socket, mtu, timeout=DEFAULT_TIMEOUT,
                 logger=NullLogger()):
        self._socket = socket
        self.timeout = timeout
        self.mtu = mtu
        self._recv_seq_number = 0
        self._send_seq_number = 0
        self._logger = logger

    def recv(self):
        while True:
            packet_bytes = self._socket.recv(self.mtu)
            self._logger.log("Received bytes")

            try:
                packet = SAWPacket.from_bytes(packet_bytes)
            except (ValueError, IndexError):
                self._logger.log("Invalid SAW packet")
                continue

            if packet.is_fin():
                self._logger.log("FIN packet")
                self._receiver_close()
                return None
            elif packet.is_ack():
                self._logger.log("Unexpected ACK packet")
                self._logger.flush_logs()
                raise Exception("Shouldn't receive acknowledgements")
            elif self._recv_seq_number == packet.sequence_number:
                self._logger.log("Correct sequence number")
                self._acknowledge()
                self._recv_seq_number = 1 - self._recv_seq_number
                return packet.data
            else:
                self._logger.log("Incorrect sequence number")
                self._acknowledge()

    def _acknowledge(self):
        ack_packet = SAWPacket.ack_packet()
        self._logger.log("Sending ACK packet")
        self._socket.send(ack_packet.to_bytes())

    def send(self, data):
        packet = SAWPacket.data_packet(
            data[:self.mtu - HEADER_SIZE], self._send_seq_number)
        self._send_until_ack(packet)

    def _send_until_ack(self, packet):
        while True:
            self._logger.log("Sending packet")
            self._socket.send(packet.to_bytes())
            self._socket.settimeout(self.timeout)

            try:
                packet_bytes = self._socket.recv(self.mtu)
                self._logger.log("Received response")
                packet = SAWPacket.from_bytes(packet_bytes)

                if not packet.is_ack():
                    self._logger.log("Unexpected non ACK packet")
                    self._logger.flush_logs()
                    raise Exception("Should only receive acknowledgements")

            except timeout_error:
                self._logger.log("Timeout reached")
                continue
            except (ValueError, IndexError):
                self._logger.log("Invalid SAW packet")
                continue
            finally:
                self._socket.settimeout(None)

            self._logger.log("ACK packet")
            self._send_seq_number = 1 - self._send_seq_number
            return

    def close(self):
        self._send_until_ack(SAWPacket.fin_packet())
        self._logger.log("Closing socket")
        self._socket.close()

    def _receiver_close(self):
        self._acknowledge()
        self._logger.log("Closing socket")
        self._socket.close()
