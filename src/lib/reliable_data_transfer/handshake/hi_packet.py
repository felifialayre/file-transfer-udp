from dataclasses import dataclass
from lib.reliable_data_transfer.protocol import Protocol


PACKET_SIZE = 1


@dataclass
class HIPacket:
    def __init__(self, protocol):
        self.protocol = protocol

    @classmethod
    def from_bytes(cls, packet_bytes):
        protocol = Protocol(packet_bytes[0])

        return HIPacket(protocol)

    def to_bytes(self):
        protocol = self.protocol.to_bytes()

        return protocol
