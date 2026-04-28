from lib.client.client import Client
from lib.communication.protocol import Protocol
from socket import socket as skt, AF_INET, SOCK_DGRAM
from lib.parsing.client_parser import ClientParser


def main():
    args = ClientParser("download").parse()

    sv_address = (args.host, args.port)
    protocol = {
        "saw": Protocol.SAW,
        "gbn": Protocol.GBN,
    }[args.protocol]

    socket = skt(AF_INET, SOCK_DGRAM)
    client = Client(sv_address, socket)
    client.download(args.dst, args.name, protocol)


if __name__ == "__main__":
    main()
