from src.stop_and_wait.saw_packet import SAWPacket
from socket import timeout as timeout_error

DEFAULT_TIMEOUT = 30


class SAWSocket:
    def __init__(self, socket, mtu, timeout=DEFAULT_TIMEOUT):
        self._socket = socket
        self.timeout = timeout
        self.mtu = mtu
        self._recv_seq_number = 0
        self._send_seq_number = 0

    def recv(self):
        while True:
            packet_bytes = self._socket.recv(self.mtu)
            packet = SAWPacket.from_bytes(packet_bytes)

            if packet.is_fin():
                self._receiver_close()
                return None
            elif packet.is_ack():
                raise Exception("Shouldn't receive acknowledgements")
            elif self._recv_seq_number == packet.sequence_number:
                self._acknowledge()
                self._recv_seq_number = 1 - self._recv_seq_number
                return packet.data
            else:
                self._acknowledge()

    def _acknowledge(self):
        ack_packet = SAWPacket.ack_packet()
        ack_packet_bytes = ack_packet.to_bytes()
        self._socket.send(ack_packet_bytes)

    def send(self, data):
        packet = SAWPacket.data_packet(data, self._send_seq_number).to_bytes()
        self._send_until_ack(packet)

    def _send_until_ack(self, packet):
        while True:
            self._socket.send(packet)
            self._socket.settimeout(self.timeout)

            try:
                packet_bytes = self._socket.recv(self.mtu)
                packet = SAWPacket.from_bytes(packet_bytes)

                if not packet.is_ack():
                    raise Exception("Should only receive acknowledgements")

            except timeout_error:
                continue
            finally:
                self._socket.settimeout(None)

            self._send_seq_number = 1 - self._send_seq_number
            return

    def close(self):
        self._send_until_ack(SAWPacket.fin_packet().to_bytes())
        self._socket.close()

    def _receiver_close(self):
        self._acknowledge()
        self._socket.close()
