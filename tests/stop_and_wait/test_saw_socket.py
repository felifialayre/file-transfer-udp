import unittest

from lib.logging.null_logger import NullLogger
from lib.stop_and_wait.saw_socket import SAWSocket, DEFAULT_TIMEOUT, SAWPacket
from tests.mocks.socket_mock import SocketMock


class TestSawSocket(unittest.TestCase):
    def setUp(self):
        self.close_acks = 1
        self.close_sleep = 0
        self.socket_mock = SocketMock()
        self.bufsize = 1500
        self.saw_socket = SAWSocket(self.socket_mock, close_acks=self.close_acks, close_sleep=self.close_sleep)
        self.data_0 = b"hello"
        self.data_packet_0 = SAWPacket.data_packet(self.data_0, 0).to_bytes()
        self.data_1 = b"goodbye"
        self.data_packet_1 = SAWPacket.data_packet(self.data_1, 1).to_bytes()
        self.ack_packet = SAWPacket.ack_packet().to_bytes()
        self.fin_packet = SAWPacket.fin_packet().to_bytes()
        self.invalid_packet = b""

    def assert_ignores_packet(self, packet):
        self.socket_mock.send(packet)
        self.socket_mock.send(self.data_packet_0)

        self.saw_socket.recv(self.bufsize)

        packet_bytes = self.socket_mock.recv()
        packet = SAWPacket.from_bytes(packet_bytes)

        self.assertTrue(packet.is_ack())

    def test1_socket_init(self):
        timeout = 10
        logger = NullLogger()

        socket = SAWSocket(self.socket_mock, timeout, self.close_acks, self.close_sleep, logger)

        self.assertEqual(self.socket_mock, socket._socket)
        self.assertEqual(timeout, socket.timeout)
        self.assertEqual(0, socket._recv_seq_number)
        self.assertEqual(0, socket._send_seq_number)
        self.assertEqual(self.close_acks, socket._close_acks)
        self.assertEqual(self.close_sleep, socket._close_sleep)
        self.assertEqual(logger, socket._logger)

    def test2_defaults(self):
        self.assertEqual(DEFAULT_TIMEOUT, self.saw_socket.timeout)
        self.assertIsInstance(self.saw_socket._logger, NullLogger)

    def test3_acknowledge(self):
        self.saw_socket._acknowledge()

        packet_bytes = self.socket_mock.recv()
        packet = SAWPacket.from_bytes(packet_bytes)

        self.assertTrue(packet.is_ack())

    def test4_receiver_close_sends_acknowledge(self):
        self.saw_socket._answer_close()

        packet_bytes = self.socket_mock.recv()
        packet = SAWPacket.from_bytes(packet_bytes)

        self.assertTrue(packet.is_ack())

    def test5_receiver_close_closes_socket(self):
        self.saw_socket._answer_close()

        self.assertTrue(self.socket_mock.is_closed())

    def test6_recv_receives_data_packet(self):
        self.socket_mock.send(self.data_packet_0)

        result = self.saw_socket.recv(self.bufsize)

        self.assertEqual(self.data_0, result.data)

    def test7_recv_receives_sends_ack(self):
        self.socket_mock.send(self.data_packet_0)

        self.saw_socket.recv(self.bufsize)
        packet_bytes = self.socket_mock.recv()
        packet = SAWPacket.from_bytes(packet_bytes)

        self.assertTrue(packet.is_ack())

    def test8_recv_flips_sequence_number(self):
        self.socket_mock.send(self.data_packet_0)
        self.saw_socket.recv(self.bufsize)
        self.assertEqual(1, self.saw_socket._recv_seq_number)

        self.socket_mock.recv()

        self.socket_mock.send(self.data_packet_1)
        self.saw_socket.recv(self.bufsize)
        self.assertEqual(0, self.saw_socket._recv_seq_number)

    def test9_recv_ignores_wrong_sequence_number(self):
        self.socket_mock.send(self.data_packet_1)
        self.socket_mock.send(self.data_packet_0)

        result = self.saw_socket.recv(self.bufsize)

        self.assertEqual(self.data_0, result.data)

    def test10_recv_acknowledges_if_wrong_sequence_number(self):
        self.assert_ignores_packet(self.data_packet_1)

    def test11_recv_closes_when_fin_packet(self):
        self.socket_mock.send(self.fin_packet)

        result = self.saw_socket.recv(self.bufsize)

        self.assertIsNone(result.data)
        self.assertTrue(self.socket_mock.is_closed())

    def test12_recv_raises_exception_when_receiving_ack(self):
        self.socket_mock.send(self.ack_packet)

        with self.assertRaises(Exception):
            self.saw_socket.recv(self.bufsize)

    def test13_recv_ignores_invalid_packet(self):
        self.assert_ignores_packet(self.invalid_packet)

    def test14_send_sends_packet(self):
        self.socket_mock.send(self.ack_packet)

        self.saw_socket.send(self.data_0)

        packet_bytes = self.socket_mock.recv()
        packet = SAWPacket.from_bytes(packet_bytes)

        self.assertEqual(self.data_0, packet.data)

    def test15_send_sets_timeout(self):
        self.socket_mock.send(self.ack_packet)

        self.saw_socket.send(self.data_0)

        self.assertTrue(self.socket_mock.timeout_was_set())

    def test16_send_sends_another_packet_after_timeout(self):
        self.socket_mock.send(self.ack_packet)
        self.socket_mock.set_throw_timeout()

        self.saw_socket.send(self.data_0)

        packet_bytes = self.socket_mock.recv()
        packet_1 = SAWPacket.from_bytes(packet_bytes)
        packet_bytes = self.socket_mock.recv()
        packet_2 = SAWPacket.from_bytes(packet_bytes)

        self.assertEqual(self.data_0, packet_1.data)
        self.assertEqual(self.data_0, packet_2.data)

    def test17_send_resets_timeout(self):
        self.socket_mock.send(self.ack_packet)

        self.saw_socket.send(self.data_0)

        self.assertEqual(1, self.socket_mock.times_timeout_was_reset)

    def test18_send_resets_timeout_after_timeout(self):
        self.socket_mock.send(self.ack_packet)
        self.socket_mock.set_throw_timeout()

        self.saw_socket.send(self.data_0)

        self.assertEqual(2, self.socket_mock.times_timeout_was_reset)

    def test19_send_flips_sequence_number(self):
        self.socket_mock.send(self.ack_packet)

        self.saw_socket.send(self.data_0)

        self.assertEqual(1, self.saw_socket._send_seq_number)

    def test20_send_timeout_does_not_flip_sequence_number(self):
        self.socket_mock.send(self.ack_packet)
        self.socket_mock.set_throw_timeout()

        self.saw_socket.send(self.data_0)

        self.assertEqual(1, self.saw_socket._send_seq_number)

    def test21_send_raises_exception_when_receiving_data(self):
        self.socket_mock.send(self.data_packet_1)

        with self.assertRaises(Exception):
            self.saw_socket.send(self.data_0)

    def test22_send_ignores_invalid_packet(self):
        self.socket_mock.send(self.invalid_packet)
        self.socket_mock.send(self.ack_packet)

        self.saw_socket.send(self.data_0)

        self.assertEqual(1, self.saw_socket._send_seq_number)

    def test23_close_sends_fin_packet(self):
        self.socket_mock.send(self.ack_packet)

        self.saw_socket.close()
        packet_bytes = self.socket_mock.recv()
        packet = SAWPacket.from_bytes(packet_bytes)

        self.assertTrue(packet.is_fin())

    def test24_close_closes_socket(self):
        self.socket_mock.send(self.ack_packet)

        self.saw_socket.close()

        self.assertTrue(self.socket_mock.is_closed())
