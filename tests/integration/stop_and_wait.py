import threading
from socket import AF_INET, SOCK_DGRAM, socket as skt

from src.lib.stop_and_wait.saw_packet import HEADER_SIZE
from src.lib.stop_and_wait.saw_socket import SAWSocket


def sender(socket, mtu, results):
    path = "tests/data/20kb.bin"

    with open(path, "rb") as file:
        data = file.read()

    for i in range(0, len(data), mtu - HEADER_SIZE):
        socket.send(data[i:i + mtu - HEADER_SIZE])

    socket.close()

    results["sent"] = data


def receiver(socket, results):
    data = b''

    while True:
        new_data = socket.recv()

        if new_data is None:
            break

        data += new_data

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
    mtu = 1500

    saw_socket1 = SAWSocket(socket1, mtu, timeout)
    saw_socket2 = SAWSocket(socket2, mtu, timeout)

    results = {}

    receiver_thread = threading.Thread(
        target=receiver, args=(
            saw_socket1, results))
    sender_thread = threading.Thread(
        target=sender, args=(
            saw_socket2, mtu, results))

    receiver_thread.start()
    sender_thread.start()

    receiver_thread.join(timeout=0.1)
    sender_thread.join(timeout=0.1)

    assert results["sent"] == results["received"]
