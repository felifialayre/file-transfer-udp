import unittest

from lib.logging.null_logger import NullLogger
from lib.server.server import Server
from tests.mocks.socket_mock import SocketMock


class TestServer(unittest.TestCase):
    def setUp(self):
        self.socket_mock = SocketMock()
        self.address = ('127.0.0.1', 1234)
        self.path = "storage"

    def test1_init(self):
        logger = NullLogger()
        server = Server(
            self.address,
            self.path,
            self.socket_mock,
            logger)

        self.assertEqual(self.address, server._address)
        self.assertEqual(self.path, server._storage_dir_path)
        self.assertEqual(self.socket_mock, server._listener._listen_socket)
        self.assertEqual(logger, server._logger)

    def test2_defaults(self):
        server = Server(self.address, self.path, self.socket_mock)

        self.assertIsInstance(server._logger, NullLogger)
