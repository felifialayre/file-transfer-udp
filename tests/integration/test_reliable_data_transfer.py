import threading
from socket import AF_INET, SOCK_DGRAM, socket as skt

from lib.reliable_data_transfer.go_back_n.gbn_socket import GBNSocket
from lib.reliable_data_transfer.stop_and_wait.saw_socket import SAWSocket


CHUNK_SIZE = 1400


def sender(socket, results):
    path = "tests/data/20kb.bin"

    with open(path, "rb") as file:
        data = file.read()

    for i in range(0, len(data), CHUNK_SIZE):
        socket.send(data[i:i + CHUNK_SIZE])

    socket.close()

    results["sent"] = data


def receiver(socket, results):
    data = b''

    while True:
        result = socket.recv()

        if result.is_fin():
            break

        data += result.data

    results["received"] = data


def create_sockets():
    loopback = '127.0.0.1'

    socket1 = skt(AF_INET, SOCK_DGRAM)
    socket2 = skt(AF_INET, SOCK_DGRAM)

    socket1.bind((loopback, 0))
    socket2.bind((loopback, 0))

    _, port1 = socket1.getsockname()
    _, port2 = socket2.getsockname()

    socket1.connect((loopback, port2))
    socket2.connect((loopback, port1))

    return socket1, socket2


def assert_file_transfer(socket1, socket2):
    results = {}

    receiver_thread = threading.Thread(
        target=receiver, args=(
            socket1, results), daemon=True)
    sender_thread = threading.Thread(
        target=sender, args=(
            socket2, results), daemon=True)

    receiver_thread.start()
    sender_thread.start()

    receiver_thread.join(timeout=1.5)
    sender_thread.join(timeout=1.5)

    assert results["sent"] == results["received"]


def test1_stop_and_wait():
    socket1, socket2 = create_sockets()

    saw_socket1 = SAWSocket(socket1)
    saw_socket2 = SAWSocket(socket2)

    assert_file_transfer(saw_socket1, saw_socket2)


def test2_go_back_n():
    socket1, socket2 = create_sockets()

    gbn_socket1 = GBNSocket(socket1)
    gbn_socket2 = GBNSocket(socket2)

    assert_file_transfer(gbn_socket1, gbn_socket2)
