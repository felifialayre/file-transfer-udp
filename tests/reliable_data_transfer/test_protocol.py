import unittest

from lib.reliable_data_transfer.protocol import Protocol
from tests.mocks.socket_mock import SocketMock


class TestProtocol(unittest.TestCase):
    def setUp(self):
        self.saw = Protocol.SAW
        self.gbn = Protocol.GBN
        self.socket = SocketMock()

    def test1_bytes(self):
        protocol_bytes = self.saw.to_bytes()
        protocol = protocol_bytes[0]
        protocol = Protocol(protocol)

        self.assertEqual(self.saw, protocol)

        protocol_bytes = self.gbn.to_bytes()
        protocol = protocol_bytes[0]
        protocol = Protocol(protocol)

        self.assertEqual(self.gbn, protocol)

    def test2_string(self):
        self.assertEqual("SAW", self.saw.to_string())
        self.assertEqual("GBN", self.gbn.to_string())
