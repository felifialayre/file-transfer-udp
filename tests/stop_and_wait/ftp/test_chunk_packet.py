import unittest
from src.ftp.packets.chunk_packet import ChunkPacket


class TestChunkPacket(unittest.TestCase):
    def setUp(self):
        self.data = b"hola"

    def test1_packet_init(self):
        packet = ChunkPacket(False, self.data)
        self.assertEqual(self.data, packet.payload)
        self.assertFalse(packet.more_chunks)


    def test2_bytes_more_chunks_false(self):
        packet = ChunkPacket(False, self.data)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = ChunkPacket.from_bytes(packet_bytes)

        self.assertEqual(self.data, packet_from_bytes.payload)
        self.assertFalse(packet_from_bytes.more_chunks)
        self.assertEqual(packet, packet_from_bytes)

    def test3_bytes_more_chunks_true(self):
        packet = ChunkPacket(True, self.data)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = ChunkPacket.from_bytes(packet_bytes)

        self.assertEqual(self.data, packet_from_bytes.payload)
        self.assertTrue(packet_from_bytes.more_chunks)
        self.assertEqual(packet, packet_from_bytes)

