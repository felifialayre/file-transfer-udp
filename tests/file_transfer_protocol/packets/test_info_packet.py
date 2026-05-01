import unittest
from lib.file_transfer_protocol.packets.info_packet import InfoPacket, MAX_LEN


class TestInfoPacket(unittest.TestCase):
    def setUp(self):
        self.file_name = "duck.txt"

    def test1_packet_init(self):
        packet = InfoPacket(False, self.file_name)

        self.assertEqual(self.file_name, packet.file_name)
        self.assertFalse(packet._is_download)

    def test2_file_name_length(self):
        file_name = ""

        for _ in range(MAX_LEN + 1):
            file_name = file_name + "a"

        with self.assertRaises(Exception):
            InfoPacket(False, file_name)

    def test3_bytes(self):
        packet = InfoPacket(False, self.file_name)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = InfoPacket.from_bytes(packet_bytes)

        self.assertEqual(packet, packet_from_bytes)

    def test4_download(self):
        false_packet = InfoPacket(False, self.file_name)
        true_packet = InfoPacket(True, self.file_name)

        self.assertFalse(false_packet.is_download())
        self.assertTrue(true_packet.is_download())
