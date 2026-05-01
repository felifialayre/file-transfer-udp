import threading
import queue
import time
from src.lib.reliable_data_transfer.go_back_n.gbn_packet import GBNPacket, HEADER_SIZE
from lib.reliable_data_transfer.result import Result
from lib.logging.null_logger import NullLogger


class GBNSocket:
    def __init__(self, raw_socket, timeout=5, window_size=10, logger=NullLogger()):
        self._socket = raw_socket
        self.timeout = timeout
        self.N = window_size
        self._logger = logger

        self._base = 0
        self._nextseqnum = 0
        self._buffer = {}  # {seq_num: packet_bytes}
        self._window_cond = threading.Condition()
        self._timer_start = None

        # --- Estado del Receptor (Receiver) ---
        self._expectedseqnum = 0
        self._recv_queue = queue.Queue()  # Bandeja para FTProtocol.recv()

        # --- Hilos de Control ---
        self._running = True
        self._listener = threading.Thread(target=self._listen, daemon=True)
        self._listener.start()

        self._timer_worker = threading.Thread(target=self._timer_check, daemon=True)
        self._timer_worker.start()

    def _listen(self):
        """HILO ÚNICO: Recibe todo el tráfico UDP y lo clasifica."""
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
        with self._window_cond:
            distance = (ack_number - self._base) % 65536
            pending = self._nextseqnum - self._base

            if distance <= pending:

                # Traducimos ese ACK modular a nuestro número absoluto interno
                ack_absoluto = self._base + distance

                # Limpiamos el buffer hasta el ack_absoluto (inclusive)
                for i in range(self._base, ack_absoluto + 1):
                    if i in self._buffer:
                        del self._buffer[i]

                # Deslizamos la ventana (base es el siguiente paquete que esperamos)
                self._base = ack_absoluto + 1

                # Reiniciar o detener el timer
                if self._base == self._nextseqnum:
                    self._timer_start = None
                else:
                    self._timer_start = time.time()

                self._window_cond.notify_all()  # Despertamos al send()

    def _process_data(self, packet):
        """Lógica del receptor GBN."""
        if packet.sequence_number == self._expectedseqnum:
            # Paquete correcto y en orden
            self._recv_queue.put(Result(packet.fin, packet.data))
            # Enviamos ACK del paquete recibido
            self._send_raw_ack(self._expectedseqnum)
            self._expectedseqnum = (self._expectedseqnum + 1) % 256
        else:
            # Fuera de orden: reenviamos ACK del último recibido correctamente
            last_correct = (self._expectedseqnum - 1) % 256
            self._send_raw_ack(last_correct)

    def _send_raw_ack(self, seq_num):
        ack = GBNPacket.ack_packet(seq_num).to_bytes()
        self._socket.send(ack)

    def send(self, data):
        """Interfaz para FTProtocol. Bloquea si la ventana está llena."""
        with self._window_cond:
            # Control de flujo de ventana
            while self._nextseqnum >= self._base + self.N:
                self._window_cond.wait()

            # Enviamos el paquete
            packet = GBNPacket.data_packet(self._nextseqnum, data)
            p_bytes = packet.to_bytes()
            self._buffer[self._nextseqnum] = p_bytes
            self._socket.send(p_bytes)

            # Iniciar timer si es el primer paquete de la ventana
            if self._base == self._nextseqnum:
                self._timer_start = time.time()

            self._nextseqnum += 1
            return Result(False)

    def _timer_check(self):
        condition = lambda: (self._timer_start and (time.time() - self._timer_start > self.timeout))

        while self._running:
            self._window_cond.wait_for(condition, self.timeout)

            self._logger.log_critical("Timeout reached")

            for i in range(self._base, self._nextseqnum):
                if i in self._buffer:
                    self._socket.send(self._buffer[i])

            self._logger.log_info(f"Forwarded {self._nextseqnum - self._base} packets")
            self._timer_start = time.time()

    def recv(self, bufsize):
        return self._recv_queue.get()

    def close(self):
        self._running = False
        # Enviamos un FIN packet antes de cerrar (opcional, según tu diseño)
        fin = GBNPacket.data_packet(self._nextseqnum, b"", fin=True).to_bytes()
        self._socket.send(fin)
        self._socket.close()