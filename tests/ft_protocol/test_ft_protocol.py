import unittest

from lib.ft_protocol.ft_protocol import FTProtocol, CHUNK_SIZE
from lib.ft_protocol.packets.chunk_packet import ChunkPacket
from lib.ft_protocol.packets.info_packet import InfoPacket
from lib.stop_and_wait.result import Result
from tests.mocks.socket_mock import SocketMock


class MyTestCase(unittest.TestCase):
    def setUp(self):
        self.path = "tests/data/hi.txt"
        self.data = b"hi"
        self.chunk = ChunkPacket(True, self.data).to_bytes()
        self.last_chunk = ChunkPacket(False, self.data).to_bytes()
        self.socket_mock = SocketMock()
        self.d_info_packet = InfoPacket(True, "data/", "hello.txt").to_bytes()
        self.u_info_packet = InfoPacket(False, "data/", "hi.txt").to_bytes()

    def test1_recv_file_ends_when_no_more_chunks(self):
        self.socket_mock.send(Result(False, self.chunk))
        self.socket_mock.send(Result(False, self.last_chunk))

        closed = FTProtocol.recv_file(self.socket_mock, self.path)

        file = open(self.path, "r")
        line = file.readline()

        self.assertEqual("hihi", line)
        self.assertFalse(closed)

    def test2_recv_file_ends_when_fin_packet(self):
        self.socket_mock.send(Result(True, self.chunk))

        closed = FTProtocol.recv_file(self.socket_mock, self.path)

        file = open(self.path, "r")
        line = file.readline()

        self.assertEqual("", line)
        self.assertTrue(closed)

    def test3_recv_file_closes_when_invalid_path(self):
        closed = FTProtocol.recv_file(self.socket_mock, "banana/")

        self.assertTrue(closed)
        self.assertTrue(self.socket_mock.is_closed())

    def test4_send_file_sends_file(self):
        path = "tests/data/2kb.bin"

        closed = FTProtocol.send_file(self.socket_mock, path)

        self.assertFalse(closed)

        file = open(path, "rb")

        data1 = file.read(CHUNK_SIZE)
        packet1 = ChunkPacket.from_bytes(self.socket_mock.recv())

        self.assertTrue(packet1.has_more_chunks())
        self.assertEqual(data1, packet1.payload)

        data2 = file.read(CHUNK_SIZE)
        packet2 = ChunkPacket.from_bytes(self.socket_mock.recv())

        self.assertFalse(packet2.has_more_chunks())
        self.assertEqual(data2, packet2.payload)

    def test5_send_file_closes_when_invalid_path(self):
        closed = FTProtocol.send_file(self.socket_mock, "banana/")

        self.assertTrue(closed)
        self.assertTrue(self.socket_mock.is_closed())

    def test6_server_handle_return_when_fin_packet(self):
        self.socket_mock.send(Result(True, b""))

        closed = FTProtocol.server_handle(self.socket_mock, self.path)

        self.assertTrue(closed)

    def test7_server_handle_sends_when_download(self):
        self.socket_mock.send(Result(False, self.d_info_packet))

        closed = FTProtocol.server_handle(self.socket_mock, "tests/")

        self.assertFalse(closed)

        packet = ChunkPacket.from_bytes(self.socket_mock.recv())

        self.assertFalse(packet.has_more_chunks())
        self.assertEqual(b"hello", packet.payload)

    def test8_server_handle_receives_when_upload(self):
        self.socket_mock.send(Result(False, self.u_info_packet))
        self.socket_mock.send(Result(False, self.last_chunk))

        closed = FTProtocol.server_handle(self.socket_mock, "tests/")

        self.assertFalse(closed)

        file = open(self.path, "r")
        line = file.readline()

        self.assertEqual("hi", line)

    def test9_user_handle_sends_when_upload(self):
        closed = FTProtocol.user_handle(
            self.socket_mock, "tests/data/", "hello.txt", False)

        self.assertFalse(closed)

        info_packet = InfoPacket.from_bytes(self.socket_mock.recv())

        self.assertFalse(info_packet.is_download())
        self.assertEqual("tests/data/", info_packet.file_path)
        self.assertEqual("hello.txt", info_packet.file_name)

        packet = ChunkPacket.from_bytes(self.socket_mock.recv())

        self.assertFalse(packet.has_more_chunks())
        self.assertEqual(b"hello", packet.payload)

    def test10_user_handle_receives_when_download(self):
        self.socket_mock.send(Result(False, self.last_chunk))
        closed = FTProtocol.user_handle(
            self.socket_mock, "tests/data/", "hi.txt", True)

        self.assertFalse(closed)

        info_packet = InfoPacket.from_bytes(self.socket_mock.recv())

        self.assertTrue(info_packet.is_download())
        self.assertEqual("tests/data/", info_packet.file_path)
        self.assertEqual("hi.txt", info_packet.file_name)

        file = open(self.path, "r")
        line = file.readline()

        self.assertEqual("hi", line)
