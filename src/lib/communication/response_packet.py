from dataclasses import dataclass


PACKET_SIZE = 2


@dataclass
class ResponsePacket:
    def __init__(self, port):
        self.port = port

    @classmethod
    def from_bytes(cls, packet_bytes):
        port = int.from_bytes(packet_bytes[:2])

        return ResponsePacket(port)

    def to_bytes(self):
        port = self.port.to_bytes(2)

        return port
