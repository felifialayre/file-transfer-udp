import threading
from socket import socket as skt, AF_INET, SOCK_DGRAM

from lib.client.client import Client
from lib.reliable_data_transfer.protocol import Protocol
from lib.server.server import Server


# def test_handshake():
#     client_socket = skt(AF_INET, SOCK_DGRAM)
#     server_socket = skt(AF_INET, SOCK_DGRAM)
#
#     server_address = ("127.0.0.1", 35000)
#
#     client = Client(server_address, client_socket)
#     server = Server(server_address, "", server_socket)
#
#     server_thread = threading.Thread(
#         target=server._handle_message, args=(), daemon=True)
#     client_thread = threading.Thread(
#         target=client._handshake, args=[Protocol.SAW], daemon=True)
#
#     server_thread.start()
#     client_thread.start()
#
#     server_thread.join(timeout=0.6)
#     client_thread.join(timeout=0.6)
#
#     assert server._client_ports.get(client_socket.getsockname()) is not None
#     assert client._wrapped_socket is not None


def test_request():
    client_socket = skt(AF_INET, SOCK_DGRAM)
    server_socket = skt(AF_INET, SOCK_DGRAM)

    server_address = ("127.0.0.1", 35001)

    client = Client(server_address, client_socket)
    server = Server(server_address, "tests/data/server_client/", server_socket)

    server_thread = threading.Thread(
        target=server.start, args=(), daemon=True)
    client_thread = threading.Thread(
        target=client.upload, args=("tests/data/", "2kb.bin", Protocol.SAW), daemon=True)

    server_thread.start()
    client_thread.start()

    client_thread.join(timeout=0.6)
    server_thread.join(timeout=0.6)

    with open("tests/data/2kb.bin", "rb") as sent_file:
        sent_data = sent_file.read()

    with open("tests/data/server_client/2kb.bin", "rb") as recv_file:
        recv_data = recv_file.read()

    assert sent_data == recv_data


def test_multiple_clients():
    server_socket = skt(AF_INET, SOCK_DGRAM)

    server_address = ("127.0.0.1", 35002)
    server = Server(server_address, "tests/data/", server_socket)

    server_thread = threading.Thread(
        target=server.start, args=(), daemon=True)

    files = ["2kb.bin", "20kb.bin", "hello.txt", "hi.txt"]
    clients_threads = []

    for file in files:
        client_socket = skt(AF_INET, SOCK_DGRAM)
        client = Client(server_address, client_socket)

        client_thread = threading.Thread(
            target=client.download, args=("tests/data/server_client/", file, Protocol.SAW), daemon=True)

        clients_threads.append(client_thread)

    server_thread.start()

    for client_thread in clients_threads:
        client_thread.start()

    for client_thread in clients_threads:
        client_thread.join(timeout=0.6)

    server_thread.join(timeout=0.6)

    for file in files:
        with open(f"tests/data/server_client/{file}", "rb") as sent_file:
            sent_data = sent_file.read()

        with open(f"tests/data/{file}", "rb") as recv_file:
            recv_data = recv_file.read()

        assert sent_data == recv_data
