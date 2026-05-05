from dataclasses import dataclass


HEADER_SIZE = 1


@dataclass
class ChunkPacket:
    def __init__(self, more_chunks, payload):
        self._more_chunks = more_chunks
        self.payload = payload

    @classmethod
    def from_bytes(cls, packet_bytes):
        more_chunks = bool(packet_bytes[0])
        return ChunkPacket(more_chunks, packet_bytes[1:])

    def to_bytes(self):
        return bytes([1 if self._more_chunks else 0]) + self.payload

    def has_more_chunks(self):
        return self._more_chunks
