import unittest
from lib.file_transfer_protocol.packets.chunk_packet import ChunkPacket


class TestChunkPacket(unittest.TestCase):
    def setUp(self):
        self.data = b"hello"

    def test1_packet_init(self):
        packet = ChunkPacket(False, self.data)

        self.assertEqual(self.data, packet.payload)
        self.assertFalse(packet._more_chunks)

    def test2_bytes(self):
        packet = ChunkPacket(False, self.data)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = ChunkPacket.from_bytes(packet_bytes)

        self.assertEqual(self.data, packet_from_bytes.payload)
        self.assertEqual(packet, packet_from_bytes)

    def test3_has_more_chunks(self):
        false_packet = ChunkPacket(False, self.data)
        true_packet = ChunkPacket(True, self.data)

        self.assertFalse(false_packet.has_more_chunks())
        self.assertTrue(true_packet.has_more_chunks())
