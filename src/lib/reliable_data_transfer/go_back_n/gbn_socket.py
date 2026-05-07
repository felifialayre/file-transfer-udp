from threading import Thread, Condition
from queue import Queue

from lib.reliable_data_transfer.go_back_n.gbn_packet import GBNPacket, SEQ_NUM_BOUND, HEADER_SIZE
from lib.reliable_data_transfer.result import Result
from lib.logging.null_logger import NullLogger
from socket import error as socket_error
from time import sleep, perf_counter


ALPHA = 0.125
BETA = 0.25

INIT_TIMEOUT = 0.1
MIN_TIMEOUT = 0.005

MTU = 1500 - HEADER_SIZE
RECV_QUEUE_SIZE_MULTIPLIER = 3

DEFAULT_WINDOW_SIZE = 10

CLOSE_RETRIES = 10


class GBNSocket:
    def __init__(self, socket, window_size=DEFAULT_WINDOW_SIZE,
                 logger=NullLogger()):
        self._socket = socket
        self._window_size = window_size
        self._logger = logger

        self._base = 0
        self._next_seq_num = 0

        self._buffer: dict[int, GBNPacket] = {}
        self._window_cond = Condition()

        self._timer_start = None

        self._expected_seq_num = 0
        self._recv_queue = Queue(window_size * RECV_QUEUE_SIZE_MULTIPLIER)

        self._timed_seq_nums: dict[int, float] = {}

        self._dev_rtt = 0
        self._estimated_rtt = 0
        self._timeout = INIT_TIMEOUT

        self._timed_out = False

        self._closed = False

        self._logger.log_info("Launching receive thread")
        Thread(target=self._recv).start()

        self._logger.log_info("Launching timeout thread")
        Thread(target=self._handle_timeouts).start()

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

        with self._window_cond:
            self._logger.log_trace("Waiting for window to not be full")
            self._window_cond.wait_for(
                lambda: self._closed or self._window_has_space())

            if self._closed:
                self._logger.log_info("Socket is closed")
                return Result(True)

            self._logger.log_trace(
                f"Sending data with sequence number {
                    self._next_seq_num}")
            packet = GBNPacket.data_packet(self._next_seq_num, data)
            self._buffer[self._next_seq_num] = packet

            self._socket.send(packet.to_bytes())

            if self._base == self._next_seq_num:
                self._logger.log_trace(
                    f"Starting timer for packet {
                        self._next_seq_num}")
                self._timer_start = perf_counter()

            self._timed_seq_nums[self._next_seq_num] = perf_counter()

            self._next_seq_num = (self._next_seq_num + 1) % SEQ_NUM_BOUND
            self._window_cond.notify_all()

        return Result(False)

    def close(self):
        with self._window_cond:
            self._logger.log_info(
                "Waiting for sent packets to be acknowledged before closing")
            self._window_cond.wait_for(
                lambda: self._base == self._next_seq_num)

            fin_packet = GBNPacket.fin_packet()
            self._buffer[self._next_seq_num] = fin_packet
            self._logger.log_info("Sending FIN packet")
            self._socket.send(fin_packet.to_bytes())

            self._logger.log_trace(f"Starting timer for fin packet")
            self._timer_start = perf_counter()

            self._next_seq_num = (self._next_seq_num + 1) % SEQ_NUM_BOUND
            self._window_cond.notify_all()

            self._logger.log_info(
                f"Waiting for FIN packet to be acknowledged")
            self._window_cond.wait_for(
                lambda: self._base == self._next_seq_num, self._timeout * CLOSE_RETRIES)

        self._close_connection()

    def _answer_close(self):
        fin_ack_packet = GBNPacket.fin_ack_packet()
        self._logger.log_trace("Sending FIN-ACK packet")
        self._socket.send(fin_ack_packet.to_bytes())
        self._logger.log_trace("Waiting for ACK to be received")
        sleep(self._timeout)

        for _ in range(CLOSE_RETRIES):
            try:
                self._logger.log_trace("Sending FIN-ACK packet")
                self._socket.send(fin_ack_packet.to_bytes())
            except socket_error:
                self._logger.log_info("Socket was closed")
                break

            self._logger.log_trace("Waiting for ACK to be received")
            sleep(self._timeout)

        self._close_connection()

    def _close_connection(self):
        with self._window_cond:
            self._logger.log_info("Closing socket")
            self._socket.close()
            self._closed = True
            self._recv_queue.put(None)
            self._window_cond.notify_all()

    def _window_has_space(self):
        return ((self._next_seq_num - self._base) %
                SEQ_NUM_BOUND) < self._window_size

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
                packet = GBNPacket.from_bytes(packet_bytes)
            except (ValueError, IndexError, TypeError):
                self._logger.log_critical("Invalid SAW packet")
                continue

            if packet.is_ack():
                self._handle_ack(packet)
            elif packet.is_fin():
                self._handle_fin()
            else:
                self._handle_data(packet)

        self._logger.log_info("Receive thread finished")

    def _handle_ack(self, packet):
        if self._timed_out:
            self._update_timeout()
            self._timed_out = False

        with self._window_cond:
            if packet.is_fin():
                self._logger.log_info("Received FIN-ACK packet")
                self._base = (self._base + 1) % SEQ_NUM_BOUND
                self._window_cond.notify_all()
                return

            ack_number = packet.sequence_number

            if self._ack_in_window(ack_number):
                self._logger.log_trace(
                    f"Received ACK packet with correct sequence number {ack_number}")

                while self._base != ack_number:
                    if self._base in self._buffer:
                        self._logger.log_trace(
                            f"Packet {self._base} was acknowledged")
                        del self._buffer[self._base]

                    self._base = (self._base + 1) % SEQ_NUM_BOUND

                if self._base == self._next_seq_num:
                    self._logger.log_trace(f"Timer stopped")
                    self._timer_start = None
                else:
                    self._logger.log_trace(
                        f"Starting timer for packet {
                            self._base}")
                    self._timer_start = perf_counter()

                start = self._timed_seq_nums.get(ack_number)

                if start is not None:
                    self._update_timeout_after_ack(perf_counter() - start)
                    self._timed_seq_nums.clear()
            else:
                self._logger.log_trace(
                    f"Received ACK packet with incorrect sequence number {ack_number}")

            self._window_cond.notify_all()

    def _handle_fin(self):
        self._logger.log_info("Received FIN packet")
        self._answer_close()

    def _handle_data(self, packet):
        with self._window_cond:
            if packet.sequence_number == self._expected_seq_num:
                self._logger.log_trace(
                    f"Received data with correct sequence number {
                        self._expected_seq_num}")
                self._recv_queue.put(packet.data)
                self._expected_seq_num = (
                    self._expected_seq_num + 1) % SEQ_NUM_BOUND
            else:
                self._logger.log_trace(
                    f"Received data with incorrect sequence number {
                        packet.sequence_number}")

            self._acknowledge(self._expected_seq_num)

    def _acknowledge(self, seq_num):
        ack_packet = GBNPacket.ack_packet(seq_num)
        self._logger.log_trace(
            f"Sending ACK packet with sequence number {seq_num}")
        self._socket.send(ack_packet.to_bytes())

    def _ack_in_window(self, ack_number):
        distance = (ack_number - self._base) % SEQ_NUM_BOUND
        pending = (self._next_seq_num - self._base) % SEQ_NUM_BOUND

        return 0 < distance <= pending

    def _handle_timeouts(self):
        while not self._closed:
            with self._window_cond:
                self._logger.log_trace("Waiting for packet to be sent")
                self._window_cond.wait_for(
                    lambda: self._closed or self._timer_start is not None)

                if self._closed:
                    self._logger.log_info("Socket was closed")
                    self._window_cond.notify_all()
                    break

                while not self._closed:
                    self._logger.log_trace(
                        f"Waiting for packet {
                            self._base} to be acknowledged or timed out")
                    self._window_cond.wait_for(
                        lambda: self._closed or self._timeout_condition(), self._timeout)

                    if self._closed:
                        self._logger.log_info("Socket was closed")
                        self._window_cond.notify_all()
                        break

                    if self._timer_start is None:
                        self._logger.log_trace("Packet was acknowledged")
                        break

                    self._logger.log_trace("Timeout reached")
                    self._timed_out = True

                    i = self._base

                    while i != self._next_seq_num:
                        if i in self._buffer:
                            packet = self._buffer.get(i)
                            self._socket.send(packet.to_bytes())
                        i = (i + 1) % SEQ_NUM_BOUND

                    self._timed_seq_nums.clear()

                    self._logger.log_trace(
                        f"Forwarded {
                            (
                                self._next_seq_num -
                                self._base) %
                            SEQ_NUM_BOUND} packets from {
                            self._base} to {
                            self._next_seq_num -
                            1}")
                    self._update_timeout_after_timeout()
                    self._logger.log_trace(
                        f"Starting timer for packet {
                            self._base}")
                    self._timer_start = perf_counter()

        self._logger.log_trace("Timeout thread finished")

    def _timeout_condition(self):
        return self._timer_start and (
            perf_counter() - self._timer_start > self._timeout)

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
