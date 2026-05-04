import unittest

from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.handshake.response_packet import ResponsePacket
from lib.reliable_data_transfer.protocol import Protocol
from lib.reliable_data_transfer.rdt_socket import RDTSocket
from tests.mocks.socket_mock import SocketMock


class TestClient(unittest.TestCase):
    def setUp(self):
        self.socket_mock = SocketMock()
        self.address = '127.0.0.1'
        self.port = 1234
        self.protocol = Protocol.SAW
        self.socket = RDTSocket(self.socket_mock)
        self.response_packet = ResponsePacket(self.port)

    def test1_init(self):
        logger = NullLogger()

        socket = RDTSocket(self.socket_mock, logger)

        self.assertEqual(self.socket_mock, socket._socket)
        self.assertEqual(logger, socket._logger)
        self.assertIsNone(socket._wrapped_socket)

    def test2_defaults(self):
        socket = RDTSocket(self.socket_mock)

        self.assertIsInstance(socket._logger, NullLogger)
