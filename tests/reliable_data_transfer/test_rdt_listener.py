import unittest

from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.rdt_listener import RDTListener
from tests.mocks.socket_mock import SocketMock


class TestRDTListener(unittest.TestCase):
    def setUp(self):
        self.socket_mock = SocketMock()
        self.address = ('127.0.0.1', 1234)
        self.path = "storage"

    def test1_init(self):
        logger = NullLogger()
        listener = RDTListener(self.socket_mock, self.address, logger)

        self.assertEqual(self.address, listener._address)
        self.assertEqual(self.socket_mock, listener._listen_socket)
        self.assertEqual(self.socket_mock.address, self.address[0])
        self.assertEqual(self.socket_mock.port, self.address[1])
        self.assertEqual(logger, listener._logger)

    def test2_defaults(self):
        listener = RDTListener(self.socket_mock, self.address)

        self.assertIsInstance(listener._logger, NullLogger)
