import threading
from socket import socket as skt, AF_INET, SOCK_DGRAM

from lib.reliable_data_transfer.protocol import Protocol
from lib.reliable_data_transfer.rdt_listener import RDTListener
from lib.reliable_data_transfer.rdt_socket import RDTSocket


def test1_handshake():
    client_socket = skt(AF_INET, SOCK_DGRAM)
    server_socket = skt(AF_INET, SOCK_DGRAM)

    server_address = ("127.0.0.1", 35000)

    client = RDTSocket(client_socket)
    server = RDTListener(server_socket, server_address)

    server_thread = threading.Thread(
        target=server.accept, args=(), daemon=True)
    client_thread = threading.Thread(
        target=client.connect, args=(server_address, Protocol.SAW), daemon=True)

    server_thread.start()
    client_thread.start()

    server_thread.join(timeout=0.6)
    client_thread.join(timeout=0.6)

    assert server._client_ports.get(client_socket.getsockname()) is not None
    assert client._wrapped_socket is not None
