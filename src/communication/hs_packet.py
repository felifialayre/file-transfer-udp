class HSPacket:
    def __init__(self, mtu, protocol=0, port=0):
        self.protocol = protocol
        self.mtu = mtu
        self.port = port

    @classmethod
    def from_bytes(cls, packet_bytes):
        protocol = packet_bytes[0]
        mtu = int.from_bytes(packet_bytes[1:3])
        port = int.from_bytes(packet_bytes[3:5])
        return HSPacket(protocol, mtu, port)

    def to_bytes(self):
        return bytes([self.protocol, self.mtu, self.port])

    @classmethod
    def hi_packet(cls, mtu, protocol):
        return HSPacket(mtu, protocol=protocol)

    @classmethod
    def response_packet(cls, port, mtu):
        return HSPacket(mtu, port=port)


