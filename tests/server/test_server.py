import unittest

from lib.communication.hs_packet import HSPacket
from lib.communication.protocol import Protocol
from lib.logging.null_logger import NullLogger
from lib.server.server import Server, MAX_MTU, MIN_MTU, MAX_TIMEOUT, MIN_TIMEOUT
from lib.stop_and_wait.saw_socket import SAWSocket
from tests.mocks.socket_mock import SocketMock


class TestServer(unittest.TestCase):
    def setUp(self):
        self.socket_mock = SocketMock()
        self.address1 = '127.0.0.1'
        self.port1 = 1234
        self.path = "storage"
        self.server = Server(
            self.address1,
            self.port1,
            self.path,
            self.socket_mock)
        self.mtu = 1000
        self.timeout = 30
        self.protocol = Protocol.SAW
        self.hi_packet = HSPacket.hi_packet(
            self.mtu, self.timeout, self.protocol).to_bytes()
        self.address2 = "8.8.8.8"
        self.port2 = 40000

    def assert_handshake(self, packet, mtu, timeout):
        self.server._handshake(
            packet, (self.address2, self.port2), self.socket_mock)

        packet_bytes = self.socket_mock.recv()
        packet = HSPacket.from_bytes(packet_bytes)

        self.assertEqual(mtu, packet.mtu)
        self.assertEqual(timeout, packet.timeout)
        self.assertEqual(0, packet.port)
        self.assertEqual(Protocol.SAW, packet.protocol)

    def test1_init(self):
        logger = NullLogger()
        server = Server(
            self.address1,
            self.port1,
            self.path,
            self.socket_mock,
            logger)

        self.assertEqual(self.address1, server._address)
        self.assertEqual(self.path, server._storage_dir_path)
        self.assertEqual(self.socket_mock, server._socket)
        self.assertEqual(logger, server._logger)
        self.assertEqual(self.address1, self.socket_mock.address)
        self.assertEqual(self.port1, self.socket_mock.port)

    def test2_defaults(self):
        server = Server(self.address1, self.port1, self.path, self.socket_mock)

        self.assertIsInstance(server._logger, NullLogger)

    def test3_handshake_sends_response(self):
        self.assert_handshake(self.hi_packet, self.mtu, self.timeout)

    def test4_handshake_limits_max_mtu(self):
        packet = HSPacket.hi_packet(
            MAX_MTU + 1,
            self.timeout,
            self.protocol).to_bytes()
        self.assert_handshake(packet, MAX_MTU, self.timeout)

    def test5_handshake_limits_min_mtu(self):
        packet = HSPacket.hi_packet(
            MIN_MTU - 1,
            self.timeout,
            self.protocol).to_bytes()
        self.assert_handshake(packet, MIN_MTU, self.timeout)

    def test6_handshake_limits_max_timeout(self):
        packet = HSPacket.hi_packet(
            self.mtu,
            MAX_TIMEOUT + 1,
            self.protocol).to_bytes()
        self.assert_handshake(packet, self.mtu, MAX_TIMEOUT)

    def test7_handshake_limits_min_timeout(self):
        packet = HSPacket.hi_packet(
            self.mtu,
            MIN_TIMEOUT - 1,
            self.protocol).to_bytes()
        self.assert_handshake(packet, self.mtu, MIN_TIMEOUT)

    def test8_handshake_ends_if_invalid_packet(self):
        result = self.server._handshake(
            b"", (self.address2, self.port2), self.socket_mock)

        self.assertIsNone(result)

    def test9_handshake_sets_inner_socket(self):
        self.server._handshake(
            self.hi_packet,
            (self.address2,
             self.port2),
            self.socket_mock)

        self.assertEqual(self.address1, self.socket_mock.address)
        self.assertEqual(0, self.socket_mock.port)
        self.assertEqual(self.address2, self.socket_mock.r_address)
        self.assertEqual(self.port2, self.socket_mock.r_port)

    def test10_handshake_wraps_socket(self):
        socket = self.server._handshake(
            self.hi_packet, (self.address2, self.port2), self.socket_mock)

        self.assertIsInstance(socket, SAWSocket)
        self.assertEqual(self.socket_mock, socket._socket)
        self.assertEqual(self.mtu, socket.mtu)
        self.assertEqual(self.timeout, socket.timeout)
        self.assertEqual("NULL 0", socket._logger.log_id)
