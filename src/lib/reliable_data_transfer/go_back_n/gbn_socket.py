import threading
import queue
import time
from src.lib.reliable_data_transfer.go_back_n.gbn_packet import GBNPacket, HEADER_SIZE
from lib.reliable_data_transfer.result import Result
from lib.logging.null_logger import NullLogger
from gbn_packet import SEQNUM_BOUND

class GBNSocket:
    def __init__(self, raw_socket, timeout=5, window_size=10, logger=NullLogger()):
        self._socket = raw_socket
        self.timeout = timeout
        self.N = window_size
        self._logger = logger

        self._base = 0
        self._next_seqnum = 0
        self._buffer = {}  # {seq_num: packet_bytes}
        self._window_cond = threading.Condition()
        self._timer_start = None

        # --- Estado del Receptor (Receiver) ---
        self._expected_seqnum = 0
        self._recv_queue = queue.Queue()  # Bandeja para FTProtocol.recv()

        # --- Hilos de Control ---
        self._running = True
        self._listener = threading.Thread(target=self._listen, daemon=True)
        self._listener.start()

        self._timer_worker = threading.Thread(target=self._timer_check, daemon=True)
        self._timer_worker.start()

    def _listen(self):
        while self._running:
            try:
                # Recibimos el paquete crudo
                packet_bytes = self._socket.recv(4096)
                packet = GBNPacket.from_bytes(packet_bytes)

                if packet.ack:
                    self._process_ack(packet.sequence_number)
                else:
                    self._process_data(packet)
            except Exception as e:
                if self._running:
                    self._logger.log(f"Error en listener: {e}")
                break

    def _process_ack(self, ack_number):
        with (self._window_cond):
            #ESTA CONDICION ESTA MAL
            if min(self._base, self._next_seqnum) < ack_number < max(self._base, self._next_seqnum):
                i = self._base
                while i < (ack_number + 1) % SEQNUM_BOUND:
                    if i in self._buffer:
                        del self._buffer[i]
                    i = (i + 1) % SEQNUM_BOUND

                #ESTO LO DEJE A MEDIAS
                self._base = (ack_number + 1) % SEQNUM_BOUND

                if self._base == self._next_seqnum:
                    self._timer_start = None
                else:
                    self._timer_start = time.time()

                self._window_cond.notify_all()

    def _process_data(self, packet):
        if packet.sequence_number == self._expected_seqnum:
            self._recv_queue.put(Result(packet.fin, packet.data))
            self._send_raw_ack(self._expected_seqnum)
            self._expected_seqnum = (self._expected_seqnum + 1) % SEQNUM_BOUND
        else:
            last_correct = (self._expected_seqnum - 1) % SEQNUM_BOUND
            self._send_raw_ack(last_correct)

    def _send_raw_ack(self, seq_num):
        ack = GBNPacket.ack_packet(seq_num).to_bytes()
        self._socket.send(ack)

    def send(self, data):
        with self._window_cond:
            self._window_cond.wait_for(lambda: self._next_seqnum <= (self._base + self.N) % SEQNUM_BOUND)

            packet = GBNPacket.data_packet(self._next_seqnum, data)
            p_bytes = packet.to_bytes()
            self._buffer[self._next_seqnum] = p_bytes
            self._socket.send(p_bytes)

            if self._base == self._next_seqnum:
                self._timer_start = time.time()

            self._next_seqnum = (self._next_seqnum + 1) % SEQNUM_BOUND
            return Result(False)

    def _timer_check(self):
        condition = lambda: (self._timer_start and (time.time() - self._timer_start > self.timeout))

        while self._running:
            self._window_cond.wait_for(condition, self.timeout)
            self._logger.log_critical("Timeout reached")

            i = self._base
            while i < self._next_seqnum:
                if i in self._buffer:
                    self._socket.send(self._buffer[i])
                i = (i + 1) % SEQNUM_BOUND

            self._logger.log_info(f"Forwarded {self._next_seqnum - self._base} packets")
            self._timer_start = time.time()

    def recv(self, bufsize):
        return self._recv_queue.get()

    def close(self):
        self._running = False
        fin = GBNPacket.data_packet(self._next_seqnum, b"", fin=True).to_bytes()
        self._socket.send(fin)
        self._socket.close()