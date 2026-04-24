import unittest

from src.lib.communication.protocol import Protocol
from src.lib.client.client import Client
from src.lib.communication.hs_packet import HSPacket
from src.lib.stop_and_wait.saw_socket import DEFAULT_TIMEOUT
from tests.mocks.socket_mock import SocketMock


class TestClient(unittest.TestCase):
    def setUp(self):
        self.socket_mock = SocketMock()
        self.address = '127.0.0.1'
        self.mtu = 1500
        self.port = 1234
        self.file_path = ""
        self.file_name = ""
        self.protocol = Protocol.SAW
        self.timeout = DEFAULT_TIMEOUT
        self.client = Client(
            self.address,
            self.port,
            self.file_path,
            self.file_name,
            self.protocol,
            self.socket_mock)

    def test1_client_overwrites_mtu(self):
        server_msg = HSPacket.response_packet(0, self.timeout, 8080)
        self.socket_mock.send(server_msg.to_bytes())
        self.client.handshake()

        self.assertEqual(self.client._mtu, 0)

    def test2_client_overwrites_timeout(self):
        server_msg = HSPacket.response_packet(self.mtu, 0, 8080)
        self.socket_mock.send(server_msg.to_bytes())
        self.client.handshake()

        self.assertEqual(self.client._timeout, 0)

    def test3_client_only_listen_to_server(self):
        pass
        # tendríamos que hacer que el mock socket guarde en el buffer el
        # address y el port.
