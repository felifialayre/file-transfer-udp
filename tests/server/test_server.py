import unittest

from lib.communication.hs_packet import HSPacket
from lib.communication.protocol import Protocol
from lib.logging.null_logger import NullLogger
from lib.server.server import Server, MAX_TIMEOUT, MIN_TIMEOUT
from lib.stop_and_wait.result import Result
from lib.stop_and_wait.saw_socket import SAWSocket
from tests.mocks.socket_mock import SocketMock


class TestServer(unittest.TestCase):
    def setUp(self):
        self.socket_mock = SocketMock()
        self.address1 = ('127.0.0.1', 1234)
        self.path = "storage"
        self.server = Server(
            self.address1,
            self.path,
            self.socket_mock)
        self.timeout = 30
        self.protocol = Protocol.SAW
        self.hi_packet = HSPacket.hi_packet(
            self.timeout, self.protocol).to_bytes()
        self.address2 = ("8.8.8.8", 40000)

    def assert_handshake(self, packet, timeout):
        self.server._handshake(
            packet, self.address2, self.socket_mock)

        packet_bytes = self.socket_mock.recv()
        packet = HSPacket.from_bytes(packet_bytes)

        self.assertEqual(timeout, packet.timeout)
        self.assertEqual(0, packet.port)
        self.assertEqual(Protocol.SAW, packet.protocol)

    def test1_init(self):
        logger = NullLogger()
        server = Server(
            self.address1,
            self.path,
            self.socket_mock,
            logger)

        self.assertEqual(self.address1, server._address)
        self.assertEqual(self.path, server._storage_dir_path)
        self.assertEqual(self.socket_mock, server._socket)
        self.assertEqual(logger, server._logger)
        self.assertEqual(self.address1[0], self.socket_mock.address)
        self.assertEqual(self.address1[1], self.socket_mock.port)
        self.assertEqual({}, self.server._client_ports)

    def test2_defaults(self):
        server = Server(self.address1, self.path, self.socket_mock)

        self.assertIsInstance(server._logger, NullLogger)

    def test3_handshake_sends_response(self):
        self.assert_handshake(self.hi_packet, self.timeout)

    def test4_handshake_limits_max_timeout(self):
        packet = HSPacket.hi_packet(
            MAX_TIMEOUT + 1,
            self.protocol).to_bytes()
        self.assert_handshake(packet, MAX_TIMEOUT)

    def test5_handshake_limits_min_timeout(self):
        packet = HSPacket.hi_packet(
            MIN_TIMEOUT - 1,
            self.protocol).to_bytes()
        self.assert_handshake(packet, MIN_TIMEOUT)

    def test6_handshake_ends_if_invalid_packet(self):
        result = self.server._handshake(
            b"", self.address2, self.socket_mock)

        self.assertIsNone(result)

    def test8_handshake_sets_inner_socket(self):
        self.server._handshake(
            self.hi_packet,
            self.address2,
            self.socket_mock)

        self.assertEqual(self.address1[0], self.socket_mock.address)
        self.assertEqual(0, self.socket_mock.port)
        self.assertEqual(self.address2[0], self.socket_mock.r_address)
        self.assertEqual(self.address2[1], self.socket_mock.r_port)

    def test9_handshake_wraps_socket(self):
        socket, logger = self.server._handshake(
            self.hi_packet, self.address2, self.socket_mock)

        self.assertIsInstance(socket, SAWSocket)
        self.assertEqual(self.socket_mock, socket._socket)
        self.assertEqual(self.timeout, socket.timeout)
        self.assertEqual("NULL 0 SOCKET", socket._logger.log_id)
        self.assertEqual("NULL 0", logger.log_id)

    def test10_handshake_saves_client(self):
        self.server._handshake(
            self.hi_packet, self.address2, self.socket_mock)

        packet = self.socket_mock.recv()

        with self.server._client_ports_lock:
            client_packet = self.server._client_ports.get(self.address2)

            self.assertEqual(packet, client_packet)

    def test11_handle_message_resends_when_old_client(self):
        packet = HSPacket.response_packet(20, 0).to_bytes()
        self.server._client_ports[("127.0.0.1", 1234)] = packet
        self.socket_mock.send(self.hi_packet)

        self.server._handle_message()

        sent_packet = self.socket_mock.recv()

        self.assertEqual(packet, sent_packet)

    def test12_handle_request_deletes_client(self):
        self.socket_mock.send(Result(True))
        address = ("127.0.0.1", 1234)

        with self.server._client_ports_lock:
            self.server._client_ports[address] = None

        self.server._handle_request(self.socket_mock, address)

        with self.server._client_ports_lock:
            client = self.server._client_ports.get(address)

        self.assertIsNone(client)
