from src.rdt_protocols.protocol import Protocol


class HSPacket:
    def __init__(self, mtu, timeout, protocol=0, port=0):
        self.protocol = protocol
        self.mtu = mtu
        self.port = port
        self.timeout = timeout

    @classmethod
    def from_bytes(cls, packet_bytes):
        protocol = Protocol.from_bytes(packet_bytes[0])
        mtu = int.from_bytes(packet_bytes[1:3])
        port = int.from_bytes(packet_bytes[3:5])
        return HSPacket(protocol, mtu, port)

    def to_bytes(self):
        protocol = self.protocol.to_bytes()
        mtu = self.mtu.to_bytes(2)
        port = self.port.to_bytes(2)

        return protocol + mtu + port

    @classmethod
    def hi_packet(cls, mtu, protocol, timeout):
        return HSPacket(mtu, timeout, protocol=protocol)

    @classmethod
    def response_packet(cls, port, mtu, timeout):
        return HSPacket(mtu, timeout, port=port)


