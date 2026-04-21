from dataclasses import dataclass


@dataclass
class ChunkPacket:
    def __init__(self, more_chunks, payload):
        self.more_chunks = more_chunks
        self.payload = payload

    @classmethod
    def from_bytes(cls, packet_bytes):
        more_chunks = bool(packet_bytes[0])
        return ChunkPacket(more_chunks, packet_bytes[1:])

    def to_bytes(self):
        return bytes([1 if self.more_chunks else 0]) + self.payload
        #si casteas el bool con False no anda, y con True creo q te da 0
