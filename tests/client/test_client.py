# import unittest
#
# from lib.reliable_data_transfer.handshake.protocol import Protocol
# from lib.client.client import Client
# from lib.reliable_data_transfer.handshake.hi_packet import HIPacket
# from lib.reliable_data_transfer.handshake.response_packet import ResponsePacket
# from lib.logging.null_logger import NullLogger
# from lib.reliable_data_transfer.stop_and_wait.saw_socket import SAWSocket
# from tests.mocks.socket_mock import SocketMock
#
#
# class TestClient(unittest.TestCase):
#     def setUp(self):
#         self.socket_mock = SocketMock()
#         self.address = '127.0.0.1'
#         self.port = 1234
#         self.protocol = Protocol.SAW
#         self.client = Client(
#             (self.address,
#              self.port),
#             self.socket_mock)
#         self.response_packet = ResponsePacket(self.port)
#
#     def assert_config(self):
#         self.assertEqual(self.address, self.socket_mock.r_address)
#         self.assertEqual(self.port, self.socket_mock.r_port)
#         self.assertIsInstance(self.client._wrapped_socket, SAWSocket)
#         self.assertEqual(
#             "NULL SOCKET",
#             self.client._wrapped_socket._logger.log_id)
#         self.assertEqual(self.socket_mock, self.client._wrapped_socket._socket)
#
#     def test1_init(self):
#         logger = NullLogger()
#
#         client = Client((self.address, self.port), self.socket_mock, logger)
#
#         self.assertEqual((self.address, self.port), client._srv_address)
#         self.assertEqual(self.socket_mock, client._socket)
#         self.assertEqual(logger, client._logger)
#         self.assertIsNone(client._wrapped_socket)
#         self.assertEqual("0.0.0.0", self.socket_mock.address)
#         self.assertEqual(0, self.socket_mock.port)
#
#     def test2_defaults(self):
#         client = Client((self.address, self.port), self.socket_mock)
#
#         self.assertIsInstance(client._logger, NullLogger)
#
#     def test_3_config_connection_connects_and_wraps_socket(self):
#         self.client._config_connection(self.response_packet, self.protocol)
#
#         self.assert_config()
#
#     def test_4_handshake_sends_hi_message(self):
#         self.socket_mock.send(self.response_packet.to_bytes())
#
#         self.client._handshake(self.protocol)
#
#         packet_bytes = self.socket_mock.recv()
#         packet = HIPacket.from_bytes(packet_bytes)
#
#         self.assertEqual(self.protocol, packet.protocol)
#
#     def test_5_handshake_configs_from_server_response(self):
#         self.socket_mock.send(self.response_packet.to_bytes())
#
#         self.client._handshake(self.protocol)
#
#         self.assert_config()
#
#     def test_6_handshake_ignores_wrong_address(self):
#         packet = ResponsePacket(30)
#         self.socket_mock.return_wrong_address()
#         self.socket_mock.send(packet.to_bytes())
#         self.socket_mock.send(self.response_packet.to_bytes())
#
#         self.client._handshake(self.protocol)
#
#         self.assert_config()
#
#     def test_7_handshake_ignores_invalid_packet(self):
#         self.socket_mock.send(None)
#         self.socket_mock.send(self.response_packet.to_bytes())
#
#         self.client._handshake(self.protocol)
#
#         self.assert_config()
#
#     def test_8_handshake_repeats_hi_message_after_timeout(self):
#         self.socket_mock.send(self.response_packet.to_bytes())
#         self.socket_mock.set_throw_timeout()
#
#         self.client._handshake(self.protocol)
#
#         for _ in range(2):
#             packet_bytes = self.socket_mock.recv()
#             packet = HIPacket.from_bytes(packet_bytes)
#
#             self.assertEqual(self.protocol, packet.protocol)
