import threading
from socket import socket as skt, AF_INET, SOCK_DGRAM
from lib.file_transfer_protocol.ft_protocol import FTProtocol
from lib.reliable_data_transfer.stop_and_wait.saw_socket import SAWSocket


def create_sockets():
    client_socket = skt(AF_INET, SOCK_DGRAM)
    server_socket = skt(AF_INET, SOCK_DGRAM)

    client_socket.bind(('0.0.0.0', 0))
    server_socket.bind(('0.0.0.0', 0))

    client_address = client_socket.getsockname()
    server_address = server_socket.getsockname()

    client_socket.connect(server_address)
    server_socket.connect(client_address)

    client_socket = SAWSocket(client_socket)
    server_socket = SAWSocket(server_socket)

    return client_socket, server_socket


def launch_threads(server_socket, client_socket,
                   server_path, client_path, is_download):
    server_thread = threading.Thread(
        target=FTProtocol.server_handle, args=(
            server_socket, server_path), daemon=True)
    client_thread = threading.Thread(
        target=FTProtocol.client_handle, args=(
            (client_socket, client_path, "2kb.bin", is_download)), daemon=True)

    server_thread.start()
    client_thread.start()

    server_thread.join(timeout=0.6)
    client_thread.join(timeout=0.6)

    server_socket.close()


def test1_download():
    client_socket, server_socket = create_sockets()

    launch_threads(
        server_socket,
        client_socket,
        "tests/data/",
        "tests/data/ftp/",
        True)

    with open("tests/data/2kb.bin", "rb") as sent_file:
        sent_data = sent_file.read()

    with open("tests/data/ftp/2kb.bin", "rb") as recv_file:
        recv_data = recv_file.read()

    assert sent_data == recv_data


def test2_upload():
    client_socket, server_socket = create_sockets()

    launch_threads(
        server_socket,
        client_socket,
        "tests/data/ftp/",
        "tests/data/",
        False)

    with open("tests/data/2kb.bin", "rb") as sent_file:
        sent_data = sent_file.read()

    with open("tests/data/ftp/2kb.bin", "rb") as recv_file:
        recv_data = recv_file.read()

    assert sent_data == recv_data
