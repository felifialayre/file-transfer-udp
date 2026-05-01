import unittest
from lib.reliable_data_transfer.handshake.hi_packet import HIPacket
from lib.reliable_data_transfer.protocol import Protocol


class TestFirstPacket(unittest.TestCase):
    def setUp(self):
        self.protocol = Protocol.SAW

    def test1_packet_init(self):
        packet = HIPacket(self.protocol)

        self.assertEqual(self.protocol, packet.protocol)

    def test2_bytes(self):
        packet = HIPacket(self.protocol)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = HIPacket.from_bytes(packet_bytes)

        self.assertEqual(packet, packet_from_bytes)
