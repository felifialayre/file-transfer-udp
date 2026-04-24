from dataclasses import dataclass
from lib.communication.protocol import Protocol


@dataclass
class HSPacket:
    def __init__(self, mtu, timeout, protocol=Protocol.SAW, port=0):
        self.protocol = protocol
        self.mtu = mtu
        self.port = port
        self.timeout = timeout

    @classmethod
    def from_bytes(cls, packet_bytes):
        protocol = Protocol(packet_bytes[0])
        mtu = int.from_bytes(packet_bytes[1:3], "big")
        port = int.from_bytes(packet_bytes[3:5], "big")
        timeout = int.from_bytes(packet_bytes[5:7], "big")
        return HSPacket(mtu, timeout, protocol, port)

    def to_bytes(self):
        protocol = self.protocol.to_bytes()
        mtu = self.mtu.to_bytes(2, "big")
        port = self.port.to_bytes(2, "big")
        timeout = self.timeout.to_bytes(2, "big")
        return protocol + mtu + port + timeout

    @classmethod
    def hi_packet(cls, mtu, timeout, protocol):
        return HSPacket(mtu, timeout, protocol=protocol)

    @classmethod
    def response_packet(cls, mtu, timeout, port):
        return HSPacket(mtu, timeout, port=port)
