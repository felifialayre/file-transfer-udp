import threading
import queue
import time
from lib.reliable_data_transfer.go_back_n.gbn_packet import GBNPacket, SEQNUM_BOUND
from lib.reliable_data_transfer.result import Result
from lib.logging.null_logger import NullLogger

class GBNSocket:
    def __init__(self, raw_socket, timeout=0.1, window_size=10, logger=NullLogger()):
        self._socket = raw_socket
        self.timeout = timeout
        self.N = window_size
        self._logger = logger

        self._base = 0
        self._next_seqnum = 0
        self._buffer = {}  # {seq_num: packet_bytes}
        self._window_cond = threading.Condition()
        self._timer_start = None

        self._expected_seqnum = 0
        self._recv_queue = queue.Queue()

        self._running = True
        self._listener = threading.Thread(target=self._listen)
        self._listener.start()

        self._timer_worker = threading.Thread(target=self._timer_check)
        self._timer_worker.start()

    def _listen(self):
        while self._running:
            try:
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
            if self._ack_in_window(ack_number):
                while self._base != ack_number:
                    if self._base in self._buffer:
                        del self._buffer[self._base]
                    self._base = (self._base + 1) % SEQNUM_BOUND

                if self._base == self._next_seqnum:
                    self._timer_start = None
                else:
                    self._timer_start = time.time()

                self._window_cond.notify_all()

    def _process_data(self, packet):
        if packet.sequence_number == self._expected_seqnum:
            self._recv_queue.put(Result(packet.fin, packet.data))
            self._expected_seqnum = (self._expected_seqnum + 1) % SEQNUM_BOUND
        self._send_raw_ack(self._expected_seqnum)

    def _send_raw_ack(self, seq_num):
        ack = GBNPacket.ack_packet(seq_num).to_bytes()
        self._socket.send(ack)

    def send(self, data):
        with self._window_cond:

            self._window_cond.wait_for(
                lambda: not self._running or ((self._next_seqnum - self._base) % SEQNUM_BOUND) < self.N
            )

            if not self._running:
                return Result(True)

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
            with self._window_cond:
                self._window_cond.wait_for(condition, self.timeout)
                if self._timer_start and (time.time() - self._timer_start > self.timeout):
                    self._logger.log_critical("Timeout reached")

                    i = self._base
                    while i != self._next_seqnum:
                        if i in self._buffer:
                            self._socket.send(self._buffer[i])
                        i = (i + 1) % SEQNUM_BOUND

                    self._logger.log_info(f"Forwarded {(self._next_seqnum - self._base) % SEQNUM_BOUND} packets")
                    self._timer_start = time.time()

    def _distance(self, start, end):
        return (end - start) % SEQNUM_BOUND


    def recv(self):
        return self._recv_queue.get()



    def _ack_in_window(self, ack_number):
        distance = (ack_number - self._base) % SEQNUM_BOUND
        pending = (self._next_seqnum - self._base) % SEQNUM_BOUND

        return 0 < distance <= pending


    def close(self):
        self._running = False
        fin = GBNPacket.data_packet(self._next_seqnum, b"", fin=True).to_bytes()
        self._socket.send(fin)
        self._socket.close()

    """""
    def close(self):
        with self._window_cond:
            # 1. Esperar a que todos los datos anteriores estén ACKeados
            self._window_cond.wait_for(
                lambda: self._base == self._next_seqnum
            )

            # 2. Mandar FIN como paquete confiable
            fin_packet = GBNPacket.data_packet(self._next_seqnum, b"", fin=True)
            fin_bytes = fin_packet.to_bytes()

            self._buffer[self._next_seqnum] = fin_bytes
            self._socket.send(fin_bytes)

            # Como FIN es ahora el único paquete pendiente, arranco timer
            self._timer_start = time.time()

            # Guardo cuál debería ser la base cuando el FIN esté ACKeado
            self._next_seqnum = (self._next_seqnum + 1) % SEQNUM_BOUND
            expected_base = self._next_seqnum

            # 3. Esperar ACK del FIN
            self._window_cond.wait_for(
                lambda: self._base == expected_base
            )

            # 4. Ahora sí cierro threads
            self._running = False
            self._window_cond.notify_all()

        try:
            self._socket.close()
        except OSError:
            pass
    """""