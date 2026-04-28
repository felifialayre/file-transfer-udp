from lib.client.client import Client
from lib.communication.protocol import Protocol
from socket import socket as skt, AF_INET, SOCK_DGRAM
from lib.logging.logger import Logger
from lib.parsing.client_parser import ClientParser


def main():
    args = ClientParser("download").parse()

    sv_address = (args.host, args.port)
    protocol = {
        "saw": Protocol.SAW,
        "gbn": Protocol.GBN,
    }[args.protocol]

    socket = skt(AF_INET, SOCK_DGRAM)
    file = open("logs/client.log", "w")
    logger = Logger(file, log_id="CLIENT", debug=False)
    client = Client(sv_address, socket, logger)
    client.download(args.dst, args.name, protocol)


if __name__ == "__main__":
    main()
