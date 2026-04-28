from dataclasses import dataclass
from lib.communication.protocol import Protocol


PACKET_SIZE = 5


@dataclass
class HSPacket:
    def __init__(self, timeout, protocol=Protocol.SAW, port=0):
        self.protocol = protocol
        self.port = port
        self.timeout = timeout

    @classmethod
    def from_bytes(cls, packet_bytes):
        protocol = Protocol(packet_bytes[0])
        port = int.from_bytes(packet_bytes[1:3])
        timeout = int.from_bytes(packet_bytes[3:5])
        return HSPacket(timeout, protocol, port)

    def to_bytes(self):
        protocol = self.protocol.to_bytes()
        port = self.port.to_bytes(2)
        timeout = self.timeout.to_bytes(2)
        return protocol + port + timeout

    @classmethod
    def hi_packet(cls, timeout, protocol):
        return HSPacket(timeout, protocol=protocol)

    @classmethod
    def response_packet(cls, timeout, port):
        return HSPacket(timeout, port=port)
