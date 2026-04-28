from lib.logging.logger import Logger
from lib.server.server import Server
from socket import socket as skt, AF_INET, SOCK_DGRAM


def main():
    address = "127.0.0.1"
    port = 35000
    storage_path = "../data/"
    socket = skt(AF_INET, SOCK_DGRAM)
    logger = Logger(log_id="SERVER", debug=True)

    server = Server(address, port, storage_path, socket, logger)
    server.start()


if __name__ == "__main__":
    main()
