import unittest
from lib.reliable_data_transfer.stop_and_wait.saw_packet import SAWPacket


class TestSAWPacket(unittest.TestCase):
    def setUp(self):
        self.data = b"hello"
        self.sequence_number = 0

    def test1_packet_init(self):
        packet = SAWPacket(self.data, self.sequence_number, False, False)

        self.assertEqual(self.data, packet.data)
        self.assertEqual(self.sequence_number, packet.sequence_number)
        self.assertFalse(packet._ack)
        self.assertFalse(packet._fin)

    def test2_bytes(self):
        packet = SAWPacket(self.data, self.sequence_number, False, False)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = SAWPacket.from_bytes(packet_bytes)

        self.assertEqual(self.data, packet_from_bytes.data)
        self.assertEqual(packet, packet_from_bytes)

    def test3_data_packet(self):
        data_packet = SAWPacket.data_packet(self.data, self.sequence_number)

        self.assertEqual(self.data, data_packet.data)
        self.assertEqual(self.sequence_number, data_packet.sequence_number)
        self.assertFalse(data_packet.is_ack())
        self.assertFalse(data_packet.is_fin())

    def test4_ack_packet(self):
        ack_packet = SAWPacket.ack_packet(0)

        self.assertEqual(b"", ack_packet.data)
        self.assertEqual(0, ack_packet.sequence_number)
        self.assertTrue(ack_packet.is_ack())
        self.assertFalse(ack_packet.is_fin())

    def test5_fin_packet(self):
        fin_packet = SAWPacket.fin_packet()

        self.assertEqual(b"", fin_packet.data)
        self.assertEqual(0, fin_packet.sequence_number)
        self.assertFalse(fin_packet.is_ack())
        self.assertTrue(fin_packet.is_fin())

    def test6_fin_ack_packet(self):
        fin_ack_packet = SAWPacket.fin_ack_packet()

        self.assertEqual(b"", fin_ack_packet.data)
        self.assertEqual(0, fin_ack_packet.sequence_number)
        self.assertTrue(fin_ack_packet.is_ack())
        self.assertTrue(fin_ack_packet.is_fin())

    def test7_invalid_packet(self):
        invalid_packet = b""

        with self.assertRaises(ValueError):
            SAWPacket.from_bytes(invalid_packet)
