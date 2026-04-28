import unittest
from lib.communication.hs_packet import HSPacket
from lib.communication.protocol import Protocol


class TestFirstPacket(unittest.TestCase):
    def setUp(self):
        self.timeout = 10
        self.protocol = Protocol.GBN
        self.port = 100

    def test1_packet_init(self):
        packet = HSPacket(self.timeout, self.protocol, self.port)

        self.assertEqual(self.protocol, packet.protocol)
        self.assertEqual(self.port, packet.port)
        self.assertEqual(self.timeout, packet.timeout)

    def test2_defaults(self):
        packet = HSPacket(self.timeout)

        self.assertEqual(Protocol.SAW, packet.protocol)
        self.assertEqual(0, packet.port)

    def test3_bytes(self):
        packet = HSPacket(self.timeout, self.protocol, self.port)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = HSPacket.from_bytes(packet_bytes)

        self.assertEqual(packet, packet_from_bytes)

    def test4_hi_packet(self):
        packet = HSPacket.hi_packet(self.timeout, self.protocol)

        self.assertEqual(self.protocol, packet.protocol)
        self.assertEqual(self.timeout, packet.timeout)
        self.assertEqual(0, packet.port)

    def test5_response_packet(self):
        packet = HSPacket.response_packet(self.timeout, self.port)

        self.assertEqual(self.port, packet.port)
        self.assertEqual(self.timeout, packet.timeout)
        self.assertEqual(Protocol.SAW, packet.protocol)
