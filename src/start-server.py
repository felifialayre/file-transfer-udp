from lib.logging.logger import Logger
from lib.parsing.server_parser import ServerParser
from socket import socket as skt, AF_INET, SOCK_DGRAM
from lib.server.server import Server


def main():
    args = ServerParser().parse()
    file = open("logs/server.log", "w")
    logger = Logger(file, log_id="SERVER", debug=False)
    socket = skt(AF_INET, SOCK_DGRAM)

    server = Server(
        (args.host,
         args.port),
        args.storage,
        socket,
        logger,
    )
    server.start()


if __name__ == "__main__":
    main()
