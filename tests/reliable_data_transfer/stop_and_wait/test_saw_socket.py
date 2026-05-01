# import unittest
#
# from lib.logging.null_logger import NullLogger
# from lib.stop_and_wait.saw_socket import SAWSocket, SAWPacket, DEFAULT_CLOSE_ACKS
# from tests.mocks.socket_mock import SocketMock
#
#
# class TestSawSocket(unittest.TestCase):
#     def setUp(self):
#         self.close_acks = 1
#         self.close_sleep = 0
#         self.socket_mock = SocketMock()
#         self.bufsize = 1500
#         self.saw_socket = SAWSocket(
#             self.socket_mock,
#             close_acks=self.close_acks)
#         self.data_0 = b"hello"
#         self.data_packet_0 = SAWPacket.data_packet(self.data_0, 0).to_bytes()
#         self.data_1 = b"goodbye"
#         self.data_packet_1 = SAWPacket.data_packet(self.data_1, 1).to_bytes()
#         self.ack_packet = SAWPacket.ack_packet().to_bytes()
#         self.fin_packet = SAWPacket.fin_packet().to_bytes()
#         self.invalid_packet = b""
#
#     def test1_socket_init(self):
#         timeout = 10
#         logger = NullLogger()
#
#         socket = SAWSocket(
#             self.socket_mock,
#             timeout,
#             self.close_acks,
#             logger)
#
#         self.assertEqual(self.socket_mock, socket._socket)
#         self.assertEqual(0, socket._recv_seq_number)
#         self.assertEqual(0, socket._send_seq_number)
#         self.assertEqual(self.close_acks, socket._close_acks)
#         self.assertEqual(self.close_sleep, socket._close_sleep)
#         self.assertEqual(logger, socket._logger)
#
#     def test2_defaults(self):
#         socket = SAWSocket(self.socket_mock)
#
#         self.assertEqual(DEFAULT_TIMEOUT, socket.timeout)
#         self.assertEqual(DEFAULT_CLOSE_ACKS, socket._close_acks)
#         self.assertEqual(DEFAULT_CLOSE_SLEEP, socket._close_sleep)
#         self.assertIsInstance(socket._logger, NullLogger)
#
#     def test3_acknowledge(self):
#         self.saw_socket._acknowledge()
#
#         packet_bytes = self.socket_mock.recv()
#         packet = SAWPacket.from_bytes(packet_bytes)
#
#         self.assertTrue(packet.is_ack())
#
#     def test4_receiver_close_sends_acknowledge(self):
#         self.saw_socket._answer_close()
#
#         packet_bytes = self.socket_mock.recv()
#         packet = SAWPacket.from_bytes(packet_bytes)
#
#         self.assertTrue(packet.is_ack())
#
#     def test5_answer_close_closes_socket(self):
#         self.saw_socket._answer_close()
#
#         self.assertTrue(self.socket_mock.is_closed())
#
#     def test6_answer_close_sends_correct_amount_of_acks(self):
#         socket = SAWSocket(
#             self.socket_mock,
#             close_acks=3,
#             close_sleep=self.close_sleep,
#         )
#
#         socket._answer_close()
#
#         for _ in range(3):
#             packet = SAWPacket.from_bytes(self.socket_mock.recv())
#             self.assertTrue(packet.is_ack())
#
#     def test7_recv_receives_data_packet(self):
#         self.socket_mock.send(self.data_packet_0)
#
#         result = self.saw_socket.recv(self.bufsize)
#
#         self.assertEqual(self.data_0, result.data)
#         self.assertFalse(result.is_fin())
#
#     def test8_recv_sends_ack(self):
#         self.socket_mock.send(self.data_packet_0)
#
#         self.saw_socket.recv(self.bufsize)
#         packet_bytes = self.socket_mock.recv()
#         packet = SAWPacket.from_bytes(packet_bytes)
#
#         self.assertTrue(packet.is_ack())
#
#     def test9_recv_flips_sequence_number(self):
#         self.socket_mock.send(self.data_packet_0)
#         self.saw_socket.recv(self.bufsize)
#         self.assertEqual(1, self.saw_socket._recv_seq_number)
#
#         self.socket_mock.recv()
#
#         self.socket_mock.send(self.data_packet_1)
#         self.saw_socket.recv(self.bufsize)
#         self.assertEqual(0, self.saw_socket._recv_seq_number)
#
#     def test10_recv_ignores_wrong_sequence_number(self):
#         self.socket_mock.send(self.data_packet_1)
#         self.socket_mock.send(self.data_packet_0)
#
#         result = self.saw_socket.recv(self.bufsize)
#
#         self.assertEqual(self.data_0, result.data)
#         self.assertFalse(result.is_fin())
#
#     def test11_recv_acknowledges_if_wrong_sequence_number(self):
#         self.socket_mock.send(self.data_packet_1)
#         self.socket_mock.send(self.data_packet_0)
#
#         self.saw_socket.recv(self.bufsize)
#
#         for _ in range(2):
#             packet_bytes = self.socket_mock.recv()
#             packet = SAWPacket.from_bytes(packet_bytes)
#
#             self.assertTrue(packet.is_ack())
#
#     def test12_recv_closes_when_fin_packet(self):
#         self.socket_mock.send(self.fin_packet)
#
#         result = self.saw_socket.recv(self.bufsize)
#
#         self.assertIsNone(result.data)
#         self.assertTrue(result.is_fin())
#         self.assertTrue(self.socket_mock.is_closed())
#
#     def test13_recv_raises_exception_when_receiving_ack(self):
#         self.socket_mock.send(self.ack_packet)
#
#         with self.assertRaises(Exception):
#             self.saw_socket.recv(self.bufsize)
#
#     def test14_recv_ignores_invalid_packet(self):
#         self.socket_mock.send(self.invalid_packet)
#         self.socket_mock.send(self.data_packet_0)
#
#         result = self.saw_socket.recv(self.bufsize)
#
#         self.assertEqual(self.data_0, result.data)
#         self.assertFalse(result.is_fin())
#
#     def test15_send_sends_packet(self):
#         self.socket_mock.send(self.ack_packet)
#
#         result = self.saw_socket.send(self.data_0)
#
#         packet_bytes = self.socket_mock.recv()
#         packet = SAWPacket.from_bytes(packet_bytes)
#
#         self.assertEqual(self.data_0, packet.data)
#         self.assertFalse(result.is_fin())
#         self.assertIsNone(result.data)
#
#     def test16_send_sets_timeout(self):
#         self.socket_mock.send(self.ack_packet)
#
#         self.saw_socket.send(self.data_0)
#
#         self.assertTrue(self.socket_mock.timeout_was_set())
#
#     def test17_send_sends_another_packet_after_timeout(self):
#         self.socket_mock.send(self.ack_packet)
#         self.socket_mock.set_throw_timeout()
#
#         self.saw_socket.send(self.data_0)
#
#         packet_bytes = self.socket_mock.recv()
#         packet_1 = SAWPacket.from_bytes(packet_bytes)
#         packet_bytes = self.socket_mock.recv()
#         packet_2 = SAWPacket.from_bytes(packet_bytes)
#
#         self.assertEqual(self.data_0, packet_1.data)
#         self.assertEqual(self.data_0, packet_2.data)
#
#     def test18_send_resets_timeout(self):
#         self.socket_mock.send(self.ack_packet)
#
#         self.saw_socket.send(self.data_0)
#
#         self.assertEqual(1, self.socket_mock.times_timeout_was_reset)
#
#     def test19_send_resets_timeout_after_timeout(self):
#         self.socket_mock.send(self.ack_packet)
#         self.socket_mock.set_throw_timeout()
#
#         self.saw_socket.send(self.data_0)
#
#         self.assertEqual(2, self.socket_mock.times_timeout_was_reset)
#
#     def test20_send_flips_sequence_number(self):
#         self.socket_mock.send(self.ack_packet)
#
#         self.saw_socket.send(self.data_0)
#
#         self.assertEqual(1, self.saw_socket._send_seq_number)
#
#     def test21_send_timeout_does_not_flip_sequence_number(self):
#         self.socket_mock.send(self.ack_packet)
#         self.socket_mock.set_throw_timeout()
#
#         self.saw_socket.send(self.data_0)
#
#         self.assertEqual(1, self.saw_socket._send_seq_number)
#
#     def test22_send_raises_exception_when_receiving_data(self):
#         self.socket_mock.send(self.data_packet_1)
#
#         with self.assertRaises(Exception):
#             self.saw_socket.send(self.data_0)
#
#     def test23_send_ignores_invalid_packet(self):
#         self.socket_mock.send(self.invalid_packet)
#         self.socket_mock.send(self.ack_packet)
#
#         self.saw_socket.send(self.data_0)
#
#         self.assertEqual(1, self.saw_socket._send_seq_number)
#
#     def test24_send_closes_when_fin_packet(self):
#         self.socket_mock.send(self.fin_packet)
#
#         result = self.saw_socket.send(self.data_0)
#
#         self.assertIsNone(result.data)
#         self.assertTrue(result.is_fin())
#         self.assertTrue(self.socket_mock.is_closed())
#
#     def test25_close_sends_fin_packet(self):
#         self.socket_mock.send(self.ack_packet)
#
#         self.saw_socket.close()
#         packet_bytes = self.socket_mock.recv()
#         packet = SAWPacket.from_bytes(packet_bytes)
#
#         self.assertTrue(packet.is_fin())
#
#     def test26_close_closes_socket(self):
#         self.socket_mock.send(self.ack_packet)
#
#         self.saw_socket.close()
#
#         self.assertTrue(self.socket_mock.is_closed())
