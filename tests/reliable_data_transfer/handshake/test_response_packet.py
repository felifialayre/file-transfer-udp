import unittest
from lib.reliable_data_transfer.handshake.response_packet import ResponsePacket


class TestFirstPacket(unittest.TestCase):
    def setUp(self):
        self.port = 3000

    def test1_packet_init(self):
        packet = ResponsePacket(self.port)

        self.assertEqual(self.port, packet.port)

    def test2_bytes(self):
        packet = ResponsePacket(self.port)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = ResponsePacket.from_bytes(packet_bytes)

        self.assertEqual(packet, packet_from_bytes)
