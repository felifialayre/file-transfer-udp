from dataclasses import dataclass

HEADER_SIZE = 3
SEQ_NUM_BOUND = 2 ** 16


@dataclass
class GBNPacket:
    def __init__(self, sequence_number, data=b"", ack=False, fin=False):
        self.sequence_number = sequence_number % SEQ_NUM_BOUND
        self.data = data
        self._ack = ack
        self._fin = fin

    @classmethod
    def from_bytes(cls, packet_bytes):
        if len(packet_bytes) < HEADER_SIZE:
            raise ValueError("Packet too short")

        flags = packet_bytes[0]

        ack = (flags & 0x80) != 0
        fin = (flags & 0x40) != 0

        seq_num = int.from_bytes(packet_bytes[1:HEADER_SIZE])
        data = packet_bytes[HEADER_SIZE:]

        return GBNPacket(seq_num, data, ack, fin)

    def to_bytes(self):
        flags = 0
        if self._ack:
            flags |= 0x80
        if self._fin:
            flags |= 0x40
        header_flags = bytes([flags])

        header_seq = self.sequence_number.to_bytes(2)

        return header_flags + header_seq + self.data

    @classmethod
    def data_packet(cls, seq_num, data):
        return cls(seq_num, data)

    @classmethod
    def ack_packet(cls, seq_num):
        return cls(seq_num, ack=True)

    def is_ack(self):
        return self._ack

    @classmethod
    def fin_packet(cls):
        return cls(0, fin=True)

    def is_fin(self):
        return self._fin

    @classmethod
    def fin_ack_packet(cls):
        return cls(0, ack=True, fin=True)
