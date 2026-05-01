# import unittest
#
# from lib.reliable_data_transfer.handshake.hi_packet import HIPacket
# from lib.reliable_data_transfer.handshake.response_packet import ResponsePacket
# from lib.reliable_data_transfer.handshake.protocol import Protocol
# from lib.logging.null_logger import NullLogger
# from lib.server.server import Server
# from lib.reliable_data_transfer.stop_and_wait.result import Result
# from lib.reliable_data_transfer.stop_and_wait.saw_socket import SAWSocket
# from tests.mocks.socket_mock import SocketMock
#
#
# class TestServer(unittest.TestCase):
#     def setUp(self):
#         self.socket_mock = SocketMock()
#         self.address1 = ('127.0.0.1', 1234)
#         self.path = "storage"
#         self.server = Server(
#             self.address1,
#             self.path,
#             self.socket_mock)
#         self.protocol = Protocol.SAW
#         self.hi_packet = HIPacket(self.protocol).to_bytes()
#         self.address2 = ("8.8.8.8", 40000)
#
#     def test1_init(self):
#         logger = NullLogger()
#         server = Server(
#             self.address1,
#             self.path,
#             self.socket_mock,
#             logger)
#
#         self.assertEqual(self.address1, server._address)
#         self.assertEqual(self.path, server._storage_dir_path)
#         self.assertEqual(self.socket_mock, server._socket)
#         self.assertEqual(logger, server._logger)
#         self.assertEqual(self.address1[0], self.socket_mock.address)
#         self.assertEqual(self.address1[1], self.socket_mock.port)
#         self.assertEqual({}, self.server._client_ports)
#
#     def test2_defaults(self):
#         server = Server(self.address1, self.path, self.socket_mock)
#
#         self.assertIsInstance(server._logger, NullLogger)
#
#     def test3_handshake_sends_response(self):
#         self.server._handshake(
#             self.hi_packet, self.address2, self.socket_mock)
#
#         packet_bytes = self.socket_mock.recv()
#         packet = ResponsePacket.from_bytes(packet_bytes)
#
#         self.assertEqual(0, packet.port)
#
#     def test5_handshake_ends_if_invalid_packet(self):
#         result = self.server._handshake(
#             b"", self.address2, self.socket_mock)
#
#         self.assertIsNone(result)
#
#     def test6_handshake_sets_inner_socket(self):
#         self.server._handshake(
#             self.hi_packet,
#             self.address2,
#             self.socket_mock)
#
#         self.assertEqual(self.address1[0], self.socket_mock.address)
#         self.assertEqual(0, self.socket_mock.port)
#         self.assertEqual(self.address2[0], self.socket_mock.r_address)
#         self.assertEqual(self.address2[1], self.socket_mock.r_port)
#
#     def test7_handshake_wraps_socket(self):
#         socket, logger = self.server._handshake(
#             self.hi_packet, self.address2, self.socket_mock)
#
#         self.assertIsInstance(socket, SAWSocket)
#         self.assertEqual(self.socket_mock, socket._socket)
#         self.assertEqual("NULL 0 SOCKET", socket._logger.log_id)
#         self.assertEqual("NULL 0", logger.log_id)
#
#     def test8_handshake_saves_client(self):
#         self.server._handshake(
#             self.hi_packet, self.address2, self.socket_mock)
#
#         packet = ResponsePacket.from_bytes(self.socket_mock.recv())
#
#         client_port = self.server._client_ports.get(self.address2)
#
#         self.assertEqual(packet.port, client_port)
#
#     def test9_handle_message_resends_when_old_client(self):
#         port = 20
#         self.server._client_ports[("127.0.0.1", 1234)] = port
#         self.socket_mock.send(self.hi_packet)
#
#         self.server._handle_message()
#
#         sent_packet = ResponsePacket.from_bytes(self.socket_mock.recv())
#
#         self.assertEqual(port, sent_packet.port)
#
#     def test10_handle_request_deletes_client(self):
#         self.socket_mock.send(Result(True))
#         address = ("127.0.0.1", 1234)
#
#         with self.server._client_ports_lock:
#             self.server._client_ports[address] = None
#
#         self.server._handle_request(self.socket_mock, address)
#
#         with self.server._client_ports_lock:
#             client = self.server._client_ports.get(address)
#
#         self.assertIsNone(client)
