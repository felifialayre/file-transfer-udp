from threading import Condition, Thread
from queue import Queue
from time import sleep, perf_counter
from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.stop_and_wait.saw_packet import SAWPacket, HEADER_SIZE
from socket import error as socket_error
from lib.reliable_data_transfer.result import Result

ALPHA = 0.125
BETA = 0.25

INIT_TIMEOUT = 0.1
MIN_TIMEOUT = 0.005

MTU = 1500 - HEADER_SIZE
RECV_QUEUE_SIZE = 10

CLOSE_RETRIES = 10


class SAWSocket:
    def __init__(self, socket, logger=NullLogger()):
        self._socket = socket

        self._recv_seq_number = 0
        self._send_seq_number = 0

        self._last_sent_time = 0

        self._last_sent_packet_was_acked = True
        self._last_sent_packet_was_acked_condition = Condition()

        self._last_sent_packet = None

        self._estimated_rtt = 0
        self._dev_rtt = 0

        self._timeout = INIT_TIMEOUT
        self._timed_out = False

        self._recv_queue = Queue(RECV_QUEUE_SIZE)

        self._closed = False

        self._logger = logger

        self._logger.log_info("Launching receive thread")
        Thread(
            target=self._recv,
        ).start()

        self._logger.log_info("Launching timeout thread")
        Thread(
            target=self._handle_timeouts,
        ).start()

    def recv(self):
        if self._closed:
            if self._recv_queue.empty():
                self._logger.log_info("No more data to receive")
                return Result(True)

        data = self._recv_queue.get()

        if data is None:
            self._logger.log_info("No more data to receive")
            return Result(True)

        self._logger.log_trace("Returning data")
        return Result(False, data)

    def send(self, data):
        if self._closed:
            self._logger.log_info("Socket is closed")
            return Result(True)

        with self._last_sent_packet_was_acked_condition:
            self._logger.log_trace(
                f"Waiting for last sent packet with sequence number {
                    self._send_seq_number} to be acknowledged")
            self._last_sent_packet_was_acked_condition.wait_for(
                lambda: self._last_sent_packet_was_acked)

            self._logger.log_trace(
                f"Sending data with sequence number {
                    self._send_seq_number}")
            packet = SAWPacket.data_packet(data[:MTU], self._send_seq_number)
            self._socket.send(packet.to_bytes())

            self._last_sent_packet = packet

            self._last_sent_packet_was_acked = False
            self._last_sent_packet_was_acked_condition.notify_all()

        return Result(False)

    def close(self):
        with self._last_sent_packet_was_acked_condition:
            self._logger.log_info(
                f"Waiting for last sent packet to be acknowledged before closing")
            self._last_sent_packet_was_acked_condition.wait_for(
                lambda: self._last_sent_packet_was_acked)

            self._logger.log_info("Sending FIN packet")
            fin_packet = SAWPacket.fin_packet()
            self._socket.send(fin_packet.to_bytes())

            self._last_sent_packet_was_acked = False
            self._last_sent_packet = fin_packet
            self._last_sent_packet_was_acked_condition.notify_all()

            self._logger.log_info(
                f"Waiting for FIN packet to be acknowledged")
            self._last_sent_packet_was_acked_condition.wait_for(
                lambda: self._last_sent_packet_was_acked, self._timeout * CLOSE_RETRIES)

            self._close_connection()

    def _answer_close(self):
        fin_ack_packet = SAWPacket.fin_ack_packet()
        self._logger.log_trace("Sending FIN-ACK packet")
        self._socket.send(fin_ack_packet.to_bytes())
        self._logger.log_trace("Waiting for ACK to be received")
        sleep(self._timeout)

        for _ in range(CLOSE_RETRIES):
            try:
                self._logger.log_trace("Forwarding FIN-ACK packet")
                self._socket.send(fin_ack_packet.to_bytes())
            except socket_error:
                self._logger.log_info("Socket was closed")
                break

            self._logger.log_trace("Waiting for ACK to be received")
            sleep(self._timeout)

        self._close_connection()

    def _close_connection(self):
        self._logger.log_info("Closing socket")
        self._socket.close()
        self._closed = True
        self._recv_queue.put(None)

        with self._last_sent_packet_was_acked_condition:
            self._last_sent_packet_was_acked = not self._last_sent_packet_was_acked
            self._last_sent_packet_was_acked_condition.notify_all()

    def _recv(self):
        while not self._closed:
            try:
                self._logger.log_trace("Receiving packet")
                packet_bytes = self._socket.recv(MTU + HEADER_SIZE)
            except socket_error:
                self._logger.log_info("Socket was closed")
                break

            if self._closed:
                self._logger.log_info("Socket was closed")
                break

            try:
                packet = SAWPacket.from_bytes(packet_bytes)
            except (ValueError, IndexError, TypeError):
                self._logger.log_critical("Invalid SAW packet")
                continue

            if packet.is_ack():
                self._handle_ack(packet)
            elif packet.is_fin():
                self._handle_fin()
                break
            else:
                self._handle_data(packet)

        self._logger.log_info("Receive thread finished")

    def _handle_fin(self):
        self._logger.log_info("Received FIN packet")
        self._answer_close()

    def _handle_ack(self, packet):
        if self._timed_out:
            self._update_timeout()
            self._timed_out = False

        with self._last_sent_packet_was_acked_condition:
            if packet.is_fin():
                self._logger.log_info("Received FIN-ACK packet")
                self._last_sent_packet_was_acked = True
                self._last_sent_packet_was_acked_condition.notify_all()
                return

            if packet.sequence_number == self._send_seq_number:
                self._last_sent_packet_was_acked = True
                self._send_seq_number = 1 - self._send_seq_number
                self._last_sent_packet_was_acked_condition.notify_all()
                self._logger.log_trace(
                    f"Received ACK packet with correct sequence number {
                        packet.sequence_number}")
            else:
                self._logger.log_trace(
                    f"Received ACK packet with incorrect sequence number {
                        packet.sequence_number}")

    def _handle_data(self, packet):
        if self._recv_seq_number == packet.sequence_number:
            self._logger.log_trace(
                f"Received data with correct sequence number {
                    self._recv_seq_number}")
            self._acknowledge(self._recv_seq_number)
            self._recv_seq_number = 1 - self._recv_seq_number
            self._recv_queue.put(packet.data)
        else:
            self._logger.log_trace(
                f"Received data with incorrect sequence number {
                    packet.sequence_number}")
            self._acknowledge(packet.sequence_number)

    def _acknowledge(self, sequence_number):
        ack_packet = SAWPacket.ack_packet(sequence_number)
        self._logger.log_trace(
            f"Sending ACK packet with sequence number {sequence_number}")
        self._socket.send(ack_packet.to_bytes())

    def _handle_timeouts(self):
        while not self._closed:
            with self._last_sent_packet_was_acked_condition:
                self._logger.log_trace("Waiting for packet to be sent")
                self._last_sent_packet_was_acked_condition.wait_for(
                    lambda: not self._last_sent_packet_was_acked)

                self._last_sent_time = perf_counter()
                self._logger.log_trace(
                    f"Starting timer for packet {
                        self._send_seq_number}")

                while not self._closed:
                    self._logger.log_trace(
                        "Waiting for packet to be acknowledged or timed out")
                    self._last_sent_packet_was_acked_condition.wait_for(
                        self._timeout_condition, self._timeout)

                    if self._closed:
                        self._logger.log_info("Socket was closed")
                        break

                    time = perf_counter()

                    if self._last_sent_packet_was_acked:
                        self._logger.log_trace("Packet was acknowledged")

                        self._update_timeout_after_ack(
                            time - self._last_sent_time)
                        break

                    self._logger.log_trace("Timeout reached")
                    self._timed_out = True

                    self._logger.log_trace("Forwarding packet")
                    self._socket.send(self._last_sent_packet.to_bytes())
                    self._last_sent_time = time
                    self._update_timeout_after_timeout()

        self._logger.log_trace("Timeout thread finished")

    def _timeout_condition(self):
        return self._last_sent_packet_was_acked or perf_counter() - \
            self._last_sent_time > self._timeout

    def _update_timeout_after_timeout(self):
        self._timeout *= 2
        self._logger.log_trace(
            f"Doubling timeout. New timeout: {
                self._timeout}")

    def _update_timeout_after_ack(self, sample_rtt):
        self._update_dev_rtt(sample_rtt)

        if self._estimated_rtt == 0:
            self._estimated_rtt = sample_rtt
        else:
            self._update_estimated_rtt(sample_rtt)

        self._update_timeout()

    def _update_dev_rtt(self, sample_rtt):
        self._dev_rtt = (1 - BETA) * self._dev_rtt + BETA * \
            abs(sample_rtt - self._estimated_rtt)

    def _update_estimated_rtt(self, sample_rtt):
        self._estimated_rtt = (
            1 - ALPHA) * self._estimated_rtt + ALPHA * sample_rtt

    def _update_timeout(self):
        self._timeout = max(
            self._estimated_rtt +
            4 *
            self._dev_rtt,
            MIN_TIMEOUT)

        self._logger.log_trace(
            f"Updating timeout with RTT. New timeout: {
                self._timeout}")
