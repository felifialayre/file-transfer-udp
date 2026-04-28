import unittest
from lib.ft_protocol.packets.info_packet import InfoPacket


class TestInfoPacket(unittest.TestCase):
    def setUp(self):
        self.file_path = "/Users/Desktop/Lab"
        self.file_name = "duck.txt"

    def test1_packet_init(self):
        packet = InfoPacket(False, self.file_path, self.file_name)

        self.assertEqual(self.file_path, packet.file_path)
        self.assertEqual(self.file_name, packet.file_name)
        self.assertFalse(packet._is_download)

    def test2_file_path_and_name_length(self):
        file_path = ""
        file_name = ""

        for _ in range(300):
            file_path = file_path + "a"
            file_name = file_name + "b"

        with self.assertRaises(Exception):
            InfoPacket(False, file_path, self.file_name)

        with self.assertRaises(Exception):
            InfoPacket(False, self.file_path, file_name)

    def test3_bytes(self):
        packet = InfoPacket(False, self.file_path, self.file_name)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = InfoPacket.from_bytes(packet_bytes)

        self.assertEqual(packet, packet_from_bytes)

    def test4_download(self):
        false_packet = InfoPacket(False, self.file_path, self.file_name)
        true_packet = InfoPacket(True, self.file_path, self.file_name)

        self.assertFalse(false_packet.is_download())
        self.assertTrue(true_packet.is_download())
