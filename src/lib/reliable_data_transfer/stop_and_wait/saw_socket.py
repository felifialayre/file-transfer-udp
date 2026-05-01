from time import sleep, perf_counter
from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.stop_and_wait.saw_packet import SAWPacket, HEADER_SIZE
from lib.reliable_data_transfer.stop_and_wait.result import Result
from socket import timeout as timeout_error

DEFAULT_CLOSE_ACKS = 5
ALPHA = 0.125
BETA = 0.25
INIT_TIMEOUT_INTERVAL = 0.5
MIN_TIMEOUT = 0.005


class SAWSocket:
    def __init__(self, socket, close_acks=DEFAULT_CLOSE_ACKS,
                 logger=NullLogger()):
        self._socket = socket
        self._close_acks = close_acks
        self._recv_seq_number = 0
        self._send_seq_number = 0
        self._logger = logger

        self._estimated_rtt = 0
        self._dev_rtt = 0
        self._timeout_interval = INIT_TIMEOUT_INTERVAL

    def recv(self, bufsize):
        while True:
            packet_bytes = self._socket.recv(bufsize + HEADER_SIZE)
            self._logger.log_trace("Received bytes")

            try:
                packet = SAWPacket.from_bytes(packet_bytes)
            except (ValueError, IndexError, TypeError):
                self._logger.log_critical("Invalid SAW packet")
                continue

            if packet.is_fin():
                self._logger.log_info("FIN packet")
                self._answer_close()
                return Result(True)
            elif packet.is_ack():
                self._logger.log_critical("Unexpected ACK packet")
                self._logger.flush_logs()
                raise Exception("Shouldn't receive acknowledgements")
            elif self._recv_seq_number == packet.sequence_number:
                self._logger.log_trace("Correct sequence number")
                self._acknowledge()
                self._recv_seq_number = 1 - self._recv_seq_number
                return Result(False, packet.data)
            else:
                self._logger.log_trace("Incorrect sequence number")
                self._acknowledge()

    def send(self, data):
        packet = SAWPacket.data_packet(data, self._send_seq_number)
        return self._send_until_ack(packet)

    def close(self):
        self._send_until_ack(SAWPacket.fin_packet())
        self._logger.log_info("Closing socket")
        self._socket.close()

    def _acknowledge(self):
        ack_packet = SAWPacket.ack_packet()
        self._logger.log_trace("Sending ACK packet")
        self._socket.send(ack_packet.to_bytes())

    def _send_until_ack(self, packet):
        retransmitted = False

        while True:
            self._logger.log_trace("Sending packet")
            self._socket.send(packet.to_bytes())
            self._socket.settimeout(self._timeout_interval)

            start = perf_counter()
            try:
                packet_bytes = self._socket.recv(HEADER_SIZE)
                self._logger.log_trace("Received response")
                packet = SAWPacket.from_bytes(packet_bytes)

                if packet.is_fin():
                    self._logger.log_info("FIN packet")
                    self._answer_close()
                    return Result(True)
                elif not packet.is_ack():
                    self._logger.log_critical("Unexpected non ACK packet")
                    self._logger.flush_logs()
                    raise Exception("Should only receive acknowledgements")

            except timeout_error:
                self._handle_timeout()
                retransmitted = True
                continue
            except (ValueError, IndexError, TypeError):
                self._logger.log_critical("Invalid SAW packet")
                retransmitted = True
                continue
            finally:
                self._socket.settimeout(None)

            self._logger.log_trace("ACK packet")

            if not retransmitted:
                sample_rtt = perf_counter() - start
                self._re_estimate_timeout_interval(sample_rtt)

            self._send_seq_number = 1 - self._send_seq_number
            return Result(False)

    def _answer_close(self):
        for _ in range(self._close_acks):
            try:
                self._acknowledge()
            except ConnectionError:
                self._logger.log_info("Receiving end was closed")
                break
            sleep(self._timeout_interval)
        self._logger.log_info("Closing socket")
        self._socket.close()

    def _handle_timeout(self):
        self._timeout_interval *= 2
        self._logger.log_info("Timeout reached")

    def _re_estimate_timeout_interval(self, sample_rtt):
        self._dev_rtt = (1 - BETA) * self._dev_rtt + BETA * \
            abs(sample_rtt - self._estimated_rtt)

        if self._estimated_rtt == 0:
            self._estimated_rtt = sample_rtt
        else:
            self._estimated_rtt = (
                1 - ALPHA) * self._estimated_rtt + ALPHA * sample_rtt

        self._timeout_interval = max(
            self._estimated_rtt + 4 * self._dev_rtt, MIN_TIMEOUT)
