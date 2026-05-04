from dataclasses import dataclass

HEADER_SIZE = 2  # Byte 0: SeqNum, Byte 1: Flags
SEQNUM_BOUND = 2**8

@dataclass
class GBNPacket:
    def __init__(self, sequence_number, data=b"", ack=False, fin=False):
        self.sequence_number = sequence_number % SEQNUM_BOUND
        self.data = data
        self.ack = ack
        self.fin = fin

    @classmethod
    def from_bytes(cls, packet_bytes):
        if len(packet_bytes) < HEADER_SIZE:
            raise ValueError("Packet too short")

        seq_num = packet_bytes[0]
        flags = packet_bytes[1]

        ack = (flags & 0x40) != 0
        fin = (flags & 0x20) != 0
        data = packet_bytes[HEADER_SIZE:]

        return GBNPacket(seq_num, data, ack, fin)

    def to_bytes(self):
        header_seq = bytes([self.sequence_number])
        flags = 0
        if self.ack: flags |= 0x40
        if self.fin: flags |= 0x20
        header_flags = bytes([flags])

        return header_seq + header_flags + self.data

    @classmethod
    def data_packet(cls, seq_num, data, fin=False):
        return cls(seq_num, data=data, fin=fin)

    @classmethod
    def ack_packet(cls, seq_num):
        return cls(seq_num, ack=True)