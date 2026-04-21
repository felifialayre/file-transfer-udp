import unittest
from src.communication.hs_packet import  HSPacket


class TestFirstPacket(unittest.TestCase):
    def setUp(self):
        self.mtu = 5
        self.timeout = 10
        self.protocol = 0
        self.port = 100

    def test1_packet_init(self):
        packet = HSPacket(self.mtu, self.timeout, self.protocol, self.port)
        self.assertEqual(self.protocol, packet.protocol)
        self.assertEqual(self.mtu, packet.mtu)
        self.assertEqual(self.port, packet.port)
        self.assertEqual(self.timeout, packet.timeout)


    def test2_bytes(self):
        packet = HSPacket(self.mtu, self.timeout, self.protocol, self.port)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = HSPacket.from_bytes(packet_bytes)

        self.assertEqual(self.protocol, packet_from_bytes.protocol)
        self.assertEqual(self.mtu, packet_from_bytes.mtu)
        self.assertEqual(self.port, packet_from_bytes.port)
        self.assertEqual(self.timeout, packet_from_bytes.timeout)

        self.assertEqual(packet, packet_from_bytes)


    def test3_hi_packet(self):
        packet = HSPacket.hi_packet(self.mtu, self.timeout, self.protocol)

        self.assertEqual(self.protocol, packet.protocol)
        self.assertEqual(self.mtu, packet.mtu)
        self.assertEqual(self.timeout, packet.timeout)


    def test4_response_packet(self):
        packet = HSPacket.response_packet(self.mtu, self.timeout, self.port,)

        self.assertEqual(self.port, packet.port)
        self.assertEqual(self.mtu, packet.mtu)
        self.assertEqual(self.timeout, packet.timeout)