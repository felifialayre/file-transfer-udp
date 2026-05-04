import unittest

from lib.client.client import Client
from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.rdt_socket import RDTSocket
from tests.mocks.socket_mock import SocketMock


class TestClient(unittest.TestCase):
    def setUp(self):
        self.socket_mock = SocketMock()
        self.address = '127.0.0.1'
        self.port = 1234

    def test1_init(self):
        logger = NullLogger()

        client = Client((self.address, self.port), self.socket_mock, logger)

        self.assertEqual((self.address, self.port), client._srv_address)
        self.assertIsInstance(client._socket, RDTSocket)
        self.assertEqual(logger, client._logger)
        self.assertEqual("0.0.0.0", self.socket_mock.address)
        self.assertEqual(0, self.socket_mock.port)

    def test2_defaults(self):
        client = Client((self.address, self.port), self.socket_mock)

        self.assertIsInstance(client._logger, NullLogger)
