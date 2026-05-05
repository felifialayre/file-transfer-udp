import threading
import queue
import time

from lib.reliable_data_transfer.go_back_n.gbn_packet import GBNPacket, SEQ_NUM_BOUND
from lib.reliable_data_transfer.result import Result
from lib.logging.null_logger import NullLogger
from socket import error as socket_error
from time import sleep


ALPHA = 0.125
BETA = 0.25

INIT_TIMEOUT = 0.1
MIN_TIMEOUT = 0.005


class GBNSocket:
    def __init__(self, raw_socket, window_size=10, logger=NullLogger()):
        self._socket = raw_socket
        self.N = window_size
        self._logger = logger

        self._base = 0
        self._next_seqnum = 0
        self._buffer = {}  # {seq_num: packet_bytes}
        self._window_cond = threading.Condition()
        self._timer_start = None

        self._expected_seqnum = 0
        self._recv_queue = queue.Queue()

        self._timed_seqnums = {}
        self._dev_rtt = 0
        self._estimated_rtt = 0
        self._timeout = INIT_TIMEOUT

        self._timeouted = False

        self._running = True

        threading.Thread(target=self._listen).start()
        threading.Thread(target=self._timer_check).start()


    def _listen(self):
        while self._running:
            try:
                packet_bytes = self._socket.recv(4096)
                packet = GBNPacket.from_bytes(packet_bytes)

                if packet.ack:
                    self._process_ack(packet.sequence_number)
                elif packet.fin:
                    should_close = False

                    with self._window_cond:
                        if packet.sequence_number == self._expected_seqnum:
                            self._expected_seqnum = (self._expected_seqnum + 1) % SEQ_NUM_BOUND
                            should_close = True

                    if should_close:
                        self._answer_close()
                else:
                    self._process_data(packet)
            except Exception:
                break


    def _process_ack(self, ack_number):
        with self._window_cond:
            if self._ack_in_window(ack_number):
                while self._base != ack_number:
                    if self._base in self._buffer:
                        del self._buffer[self._base]
                    self._base = (self._base + 1) % SEQ_NUM_BOUND

                if self._base == self._next_seqnum:
                    self._timer_start = None
                else:
                    self._timer_start = time.perf_counter()

                if self._timeouted:
                    self._update_timeout()
                    self._timeouted = False

                start = self._timed_seqnums.get(ack_number)
                if start is not None:
                    self._update_timeout_after_ack(time.perf_counter() - start)
                    self._timed_seqnums.clear()

            self._window_cond.notify_all()

    def _process_data(self, packet):
        with self._window_cond:
            if packet.sequence_number == self._expected_seqnum:
                self._recv_queue.put(packet.data)
                self._expected_seqnum = (self._expected_seqnum + 1) % SEQ_NUM_BOUND

            self._send_raw_ack(self._expected_seqnum)

    def _send_raw_ack(self, seq_num):
        ack = GBNPacket.ack_packet(seq_num).to_bytes()
        self._socket.send(ack)

    def send(self, data):
        with self._window_cond:
            self._window_cond.wait_for(
                lambda: not self._running or ((self._next_seqnum - self._base) % SEQ_NUM_BOUND) < self.N
            )

            if not self._running:
                return Result(True)

            packet = GBNPacket.data_packet(self._next_seqnum, data)
            p_bytes = packet.to_bytes()
            self._buffer[self._next_seqnum] = p_bytes

            try:
                self._socket.send(p_bytes)
            except socket_error:
                return Result(False)

            if self._base == self._next_seqnum:
                self._timer_start = time.perf_counter()

            self._timed_seqnums[self._next_seqnum] = time.perf_counter()

            self._next_seqnum = (self._next_seqnum + 1) % SEQ_NUM_BOUND
            return Result(False)

    def _timer_check(self):
        while self._running:
            with self._window_cond:
                self._window_cond.wait_for(lambda: not self._running or (self._timer_start and (time.perf_counter() - self._timer_start > self._timeout)), self._timeout)

                if not self._running:
                    break

                if self._timer_start is None:
                    continue

                self._logger.log_critical("Timeout reached")
                i = self._base

                while i != self._next_seqnum:
                    if i in self._buffer:
                        self._socket.send(self._buffer[i])
                    i = (i + 1) % SEQ_NUM_BOUND

                self._timed_seqnums.clear()

                self._logger.log_info(f"Forwarded {(self._next_seqnum - self._base) % SEQ_NUM_BOUND} packets")

                self._update_timeout_after_timeout()
                self._timeouted = True

                self._timer_start = time.perf_counter()


    def _distance(self, start, end):
        return (end - start) % SEQ_NUM_BOUND


    def recv(self):
        if not self._running:
            if self._recv_queue.empty():
                return Result(True)

        data = self._recv_queue.get()

        if data is None:
            return Result(True)

        return Result(False, data)


    def _ack_in_window(self, ack_number):
        distance = (ack_number - self._base) % SEQ_NUM_BOUND
        pending = (self._next_seqnum - self._base) % SEQ_NUM_BOUND

        return 0 < distance <= pending


    def _close_connection(self):
        with (self._window_cond):
            self._logger.log_info("Closing socket")
            self._socket.close()
            self._running = False
            self._window_cond.notify_all()


    def close(self):
        with self._window_cond:
            self._window_cond.wait_for(lambda: self._base == self._next_seqnum)

            fin_seq = self._next_seqnum

            fin = GBNPacket.data_packet(fin_seq, b"", fin=True).to_bytes()
            self._buffer[fin_seq] = fin
            self._socket.send(fin)

            self._next_seqnum = (self._next_seqnum + 1) % SEQ_NUM_BOUND

            self._window_cond.wait_for(lambda: self._base == self._next_seqnum)

        self._close_connection()


    def _answer_close(self):
        sleep(self._timeout)

        while True:
            try:
                self._send_raw_ack(self._expected_seqnum)
            except socket_error:
                break
            sleep(self._timeout)

        self._recv_queue.put(None)
        self._close_connection()

    def _update_timeout_after_timeout(self):
        self._timeout *= 2
        self._logger.log_info(f"Timeout updated: {self._timeout}")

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

        self._logger.log_info(f"Timeout updated: {self._timeout}")