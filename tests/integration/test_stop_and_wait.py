import threading
from socket import AF_INET, SOCK_DGRAM, socket as skt

from lib.stop_and_wait.saw_socket import SAWSocket


CHUNK_SIZE = 1500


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
        result = socket.recv(CHUNK_SIZE)

        if result.is_fin():
            break

        data += result.data

    results["received"] = data


def test_stop_and_wait():
    loopback = '127.0.0.1'

    socket1 = skt(AF_INET, SOCK_DGRAM)
    socket2 = skt(AF_INET, SOCK_DGRAM)

    socket1.bind((loopback, 0))
    socket2.bind((loopback, 0))

    _, port1 = socket1.getsockname()
    _, port2 = socket2.getsockname()

    socket1.connect((loopback, port2))
    socket2.connect((loopback, port1))

    timeout = 0.1
    close_acks = 1
    close_sleeps = 0.05

    saw_socket1 = SAWSocket(socket1, timeout, close_acks, close_sleeps)
    saw_socket2 = SAWSocket(socket2, timeout, close_acks, close_sleeps)

    results = {}

    receiver_thread = threading.Thread(
        target=receiver, args=(
            saw_socket1, results))
    sender_thread = threading.Thread(
        target=sender, args=(
            saw_socket2, results))

    receiver_thread.start()
    sender_thread.start()

    receiver_thread.join(timeout=0.1)
    sender_thread.join(timeout=0.1)

    assert results["sent"] == results["received"]
