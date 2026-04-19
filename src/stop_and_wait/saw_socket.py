from saw_packet import SawPacket
from socket import timeout as timeout_error

_TIMEOUT_LIMIT = 100

class SAWSocket:
    def __init__(self, socket, mtu, timeout=_TIMEOUT_LIMIT):
        self._socket = socket
        self.timeout = timeout
        self.mtu = mtu
        self._recv_seq_number = 0
        self._send_seq_number = 0

    def recv(self):
        while True:
            packet_bytes = self._socket.recv(self.mtu)
            packet = SawPacket.from_bytes(packet_bytes)

            if packet.is_fin():
                self._server_close()
                return None
            elif self._recv_seq_number == packet.sequence_number:
                self._acknowledge()
                self._recv_seq_number = 1 - self._recv_seq_number
                return packet.data

    def _acknowledge(self):
        ack_packet = SawPacket.ack_packet()
        self._socket.send(ack_packet)

    def send(self, data):
        packet = SawPacket.data_packet(data, self._send_seq_number)
        self._send_until_ack(packet)

    def _send_until_ack(self, packet):
        while True:
            self._socket.send(packet)
            self._socket.settimeout(self.timeout)

            try:
                packet_bytes = self._socket.recv()
                packet = SawPacket.from_bytes(packet_bytes)

                if not packet.is_ack():
                    continue  # veremos...

            except timeout_error:
                continue
            finally:
                self._socket.settimeout(None)

            self._send_seq_number = 1 - self._send_seq_number
            return

    def close(self):
        self._send_until_ack(SawPacket.fin_packet())
        self._socket.close()

    def _server_close(self):
        self._acknowledge()
        self._socket.close()
