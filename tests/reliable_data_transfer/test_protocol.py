import unittest

from lib.reliable_data_transfer.protocol import Protocol
from lib.reliable_data_transfer.stop_and_wait.saw_socket import SAWSocket
from tests.mocks.socket_mock import SocketMock


class TestProtocol(unittest.TestCase):
    def setUp(self):
        self.saw = Protocol.SAW
        self.gbn = Protocol.GBN
        self.socket = SocketMock

    def test1_bytes(self):
        protocol_bytes = self.saw.to_bytes()
        protocol = protocol_bytes[0]
        protocol = Protocol(protocol)

        self.assertEqual(self.saw, protocol)

        protocol_bytes = self.gbn.to_bytes()
        protocol = protocol_bytes[0]
        protocol = Protocol(protocol)

        self.assertEqual(self.gbn, protocol)

    def test2_wrap_socket(self):
        socket = self.saw.wrap_socket(self.socket)

        self.assertIsInstance(socket, SAWSocket)
