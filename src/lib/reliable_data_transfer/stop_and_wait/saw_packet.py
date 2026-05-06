from dataclasses import dataclass


HEADER_SIZE = 1


@dataclass
class SAWPacket:
    def __init__(self, data, sequence_number, ack, fin):
        self.data = data
        self.sequence_number = sequence_number
        self.ack = ack
        self.fin = fin

    @classmethod
    def from_bytes(cls, packet_bytes):
        sequence_number = (packet_bytes[0] & 0x80) != 0
        ack = (packet_bytes[0] & 0x40) != 0
        fin = (packet_bytes[0] & 0x20) != 0
        data = packet_bytes[1:]

        return SAWPacket(data, sequence_number, ack, fin)

    def to_bytes(self):
        flags = 0
        flags |= self.sequence_number << 7
        flags |= self.ack << 6
        flags |= self.fin << 5

        header = bytes([flags])
        return header + self.data

    @classmethod
    def data_packet(cls, data, sequence_number):
        return cls(data, sequence_number, False, False)

    @classmethod
    def ack_packet(cls, sequence_number):
        return cls(b"", sequence_number, True, False)

    def is_ack(self):
        return self.ack

    @classmethod
    def fin_packet(cls):
        return cls(b"", 0, False, True)

    def is_fin(self):
        return self.fin

    @classmethod
    def fin_ack_packet(cls):
        return cls(b"", 0, True, True)
