import unittest

from lib.communication.protocol import Protocol
from lib.client.client import Client, TIMEOUT
from lib.communication.hs_packet import HSPacket
from lib.logging.null_logger import NullLogger
from lib.stop_and_wait.saw_socket import SAWSocket
from tests.mocks.socket_mock import SocketMock


class TestClient(unittest.TestCase):
    def setUp(self):
        self.socket_mock = SocketMock()
        self.address = '127.0.0.1'
        self.port = 1234
        self.protocol = Protocol.SAW
        self.timeout = 5
        self.client = Client(
            (self.address,
             self.port),
            self.socket_mock)
        self.response_packet = HSPacket.response_packet(
            self.timeout, self.port)

    def assert_handshake_response(self):
        self.socket_mock.send(self.response_packet.to_bytes())

        self.client._handshake(self.protocol)

        self.assertEqual(self.address, self.socket_mock.r_address)
        self.assertEqual(self.port, self.socket_mock.r_port)
        self.assertIsInstance(self.client._wrapped_socket, SAWSocket)
        self.assertEqual(self.timeout, self.client._timeout)

    def test1_init(self):
        logger = NullLogger()

        client = Client((self.address, self.port), self.socket_mock, logger)

        self.assertEqual((self.address, self.port), client._srv_address)
        self.assertEqual(self.socket_mock, client._socket)
        self.assertEqual(logger, client._logger)
        self.assertEqual(TIMEOUT, client._timeout)
        self.assertIsNone(client._wrapped_socket)
        self.assertEqual("0.0.0.0", self.socket_mock.address)
        self.assertEqual(0, self.socket_mock.port)

    def test2_defaults(self):
        client = Client((self.address, self.port), self.socket_mock)

        self.assertIsInstance(client._logger, NullLogger)

    def test3_config_connection_overwrites_timeout(self):
        self.client._config_connection(self.response_packet, self.protocol)
        self.assertEqual(self.timeout, self.client._timeout)

    def test_4_config_connection_connects_and_wraps_socket(self):
        self.client._config_connection(self.response_packet, self.protocol)

        self.assertEqual(self.address, self.socket_mock.r_address)
        self.assertEqual(self.port, self.socket_mock.r_port)
        self.assertIsInstance(self.client._wrapped_socket, SAWSocket)
        self.assertEqual(
            "NULL SOCKET",
            self.client._wrapped_socket._logger.log_id)

    def test_5_handshake_sends_hi_message(self):
        self.socket_mock.send(self.response_packet.to_bytes())

        self.client._handshake(self.protocol)

        packet_bytes = self.socket_mock.recv()
        packet = HSPacket.from_bytes(packet_bytes)

        self.assertEqual(TIMEOUT, packet.timeout)
        self.assertEqual(self.protocol, packet.protocol)
        self.assertEqual(0, packet.port)

    def test_6_handshake_configs_from_server_response(self):
        self.assert_handshake_response()

    def test_7_handshake_ignores_wrong_address(self):
        packet = HSPacket(30, Protocol.GBN)
        self.socket_mock.return_wrong_address()
        self.socket_mock.send(packet.to_bytes())

        self.assert_handshake_response()

    def test_8_handshake_ignores_invalid_packet(self):
        self.socket_mock.send(b"")

        self.assert_handshake_response()

    def test_9_handshake_repeats_hi_message_after_timeout(self):
        self.socket_mock.send(self.response_packet.to_bytes())
        self.socket_mock.set_throw_timeout()

        self.client._handshake(self.protocol)

        for _ in range(2):
            packet_bytes = self.socket_mock.recv()
            packet = HSPacket.from_bytes(packet_bytes)

            self.assertEqual(TIMEOUT, packet.timeout)
            self.assertEqual(self.protocol, packet.protocol)
            self.assertEqual(0, packet.port)
