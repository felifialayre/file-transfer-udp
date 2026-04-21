import unittest
from src.ftp.packets.first_packet import FirstPacket


class TestFirstPacket(unittest.TestCase):
    def setUp(self):
        self.file_path = "/Users/julianalvarez/Desktop/redes/tp1/"
        self.file_name = "pato.txt"

    def test1_packet_init(self):
        packet = FirstPacket(False, self.file_path, self.file_name)
        self.assertEqual(self.file_path, packet.file_path)
        self.assertEqual(self.file_name, packet.file_name)
        self.assertFalse(packet.is_download())

    def test2_bytes_is_download_false(self):
        packet = FirstPacket(False, self.file_path, self.file_name)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = FirstPacket.from_bytes(packet_bytes)

        self.assertEqual(self.file_path, packet_from_bytes.file_path)
        self.assertEqual(self.file_name, packet_from_bytes.file_name)
        self.assertFalse(packet_from_bytes.is_download())
        self.assertEqual(packet, packet_from_bytes)

    def test3_bytes_is_download_true(self):
        packet = FirstPacket(True, self.file_path, self.file_name)
        packet_bytes = packet.to_bytes()
        packet_from_bytes = FirstPacket.from_bytes(packet_bytes)

        self.assertEqual(self.file_path, packet_from_bytes.file_path)
        self.assertEqual(self.file_name, packet_from_bytes.file_name)
        self.assertTrue(packet_from_bytes.is_download())
        self.assertEqual(packet, packet_from_bytes)

