from time import sleep
from lib.logging.null_logger import NullLogger
from lib.stop_and_wait.saw_packet import SAWPacket, HEADER_SIZE
from lib.stop_and_wait.result import Result
from socket import timeout as timeout_error

DEFAULT_TIMEOUT = 30
DEFAULT_CLOSE_ACKS = 5
DEFAULT_CLOSE_SLEEP = 1


class SAWSocket:
    def __init__(self, socket, timeout=DEFAULT_TIMEOUT, close_acks=DEFAULT_CLOSE_ACKS, close_sleep=DEFAULT_CLOSE_SLEEP,
                 logger=NullLogger()):
        self._socket = socket
        self.timeout = timeout
        self._close_acks = close_acks
        self._close_sleep = close_sleep
        self._recv_seq_number = 0
        self._send_seq_number = 0
        self._logger = logger

    def recv(self, bufsize):
        while True:
            packet_bytes = self._socket.recv(bufsize + HEADER_SIZE)
            self._logger.log("Received bytes")

            try:
                packet = SAWPacket.from_bytes(packet_bytes)
            except (ValueError, IndexError):
                self._logger.log("Invalid SAW packet")
                continue

            if packet.is_fin():
                self._logger.log("FIN packet")
                self._answer_close()
                return Result(True)
            elif packet.is_ack():
                self._logger.log("Unexpected ACK packet")
                self._logger.flush_logs()
                raise Exception("Shouldn't receive acknowledgements")
            elif self._recv_seq_number == packet.sequence_number:
                self._logger.log("Correct sequence number")
                self._acknowledge()
                self._recv_seq_number = 1 - self._recv_seq_number
                return Result(False, packet.data)
            else:
                self._logger.log("Incorrect sequence number")
                self._acknowledge()

    def _acknowledge(self):
        ack_packet = SAWPacket.ack_packet()
        self._logger.log("Sending ACK packet")
        self._socket.send(ack_packet.to_bytes())

    def send(self, data):
        packet = SAWPacket.data_packet(data, self._send_seq_number)
        return self._send_until_ack(packet)

    def _send_until_ack(self, packet):
        while True:
            self._logger.log("Sending packet")
            self._socket.send(packet.to_bytes())
            self._socket.settimeout(self.timeout)

            try:
                packet_bytes = self._socket.recv(HEADER_SIZE)
                self._logger.log("Received response")
                packet = SAWPacket.from_bytes(packet_bytes)

                if packet.is_fin():
                    self._logger.log("FIN packet")
                    self._answer_close()
                    return Result(True)
                elif not packet.is_ack():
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
            return Result(False)

    def close(self):
        self._send_until_ack(SAWPacket.fin_packet())
        self._logger.log("Closing socket")
        self._socket.close()

    def _answer_close(self):
        for _ in range(self._close_acks):
            try:
                self._acknowledge()
            except ConnectionError:
                self._logger.log("Receiving end was closed")
                break
            sleep(self._close_sleep)
        self._logger.log("Closing socket")
        self._socket.close()
