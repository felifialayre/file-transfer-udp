from dataclasses import dataclass


HEADER_SIZE = 1


@dataclass
class SAWPacket:
    def __init__(self, data, sequence_number, ack, fin):
        self.data = data
        self.sequence_number = sequence_number
        self._ack = ack
        self._fin = fin

    @classmethod
    def from_bytes(cls, packet_bytes):
        if len(packet_bytes) < HEADER_SIZE:
            raise ValueError("Packet too short")

        flags = packet_bytes[0]

        sequence_number = (flags & 0x80) != 0
        ack = (flags & 0x40) != 0
        fin = (flags & 0x20) != 0
        data = packet_bytes[HEADER_SIZE:]

        return SAWPacket(data, sequence_number, ack, fin)

    def to_bytes(self):
        flags = 0
        flags |= self.sequence_number << 7
        flags |= self._ack << 6
        flags |= self._fin << 5

        header = bytes([flags])
        return header + self.data

    @classmethod
    def data_packet(cls, data, sequence_number):
        return cls(data, sequence_number, False, False)

    @classmethod
    def ack_packet(cls, sequence_number):
        return cls(b"", sequence_number, True, False)

    def is_ack(self):
        return self._ack

    @classmethod
    def fin_packet(cls):
        return cls(b"", 0, False, True)

    def is_fin(self):
        return self._fin

    @classmethod
    def fin_ack_packet(cls):
        return cls(b"", 0, True, True)
