import argparse

from lib.client.client import Client
from lib.reliable_data_transfer.protocol import Protocol
from lib.logging.logger import Logger
from socket import socket as skt, AF_INET, SOCK_DGRAM

from lib.logging.mode import Mode


class ClientParser:
    def __init__(self, command):
        self._command = command
        self._parser = argparse.ArgumentParser(
            prog=command,
            description=f"{command.capitalize()} a file"
        )

        self._add_common_args()
        self._add_specific_args()

    def _add_common_args(self):
        verbosity = self._parser.add_mutually_exclusive_group()

        verbosity.add_argument(
            "-v", "--verbose",
            action="store_true",
            help="increase output verbosity",
        )

        verbosity.add_argument(
            "-q", "--quiet",
            action="store_true",
            help="decrease output verbosity",
        )

        self._parser.add_argument(
            "-H", "--host",
            required=True,
            help="server IP address",
        )

        self._parser.add_argument(
            "-p", "--port",
            type=int,
            required=True,
            help="server port",
        )

        self._parser.add_argument(
            "-n", "--name",
            required=True,
            help="file name",
        )

        self._parser.add_argument(
            "-r", "--protocol",
            required=True,
            choices=["saw", "gbn"],
            help="error recovery protocol",
        )

    def _add_specific_args(self):
        if self._command == "upload":
            self._parser.add_argument(
                "-s", "--src",
                required=True,
                help="source file path",
            )
        elif self._command == "download":
            self._parser.add_argument(
                "-d", "--dst",
                required=True,
                help="destination file path",
            )
        else:
            raise ValueError(f"Unknown command: {self._command}")

    def _parse(self):
        return self._parser.parse_args()

    @classmethod
    def parse_client(cls, command):
        args = ClientParser(command)._parse()

        sv_address = (args.host, args.port)
        protocol = {
            "saw": Protocol.SAW,
            "gbn": Protocol.GBN,
        }[args.protocol]

        socket = skt(AF_INET, SOCK_DGRAM)
        #file = open("logs/client.log", "w")
        file = open("client.log", "w")

        if args.verbose:
            mode = Mode.TRACE
        elif args.quiet:
            mode = Mode.CRITICAL
        else:
            mode = Mode.INFO

        logger = Logger(file, log_id="CLIENT", debug=False, mode=mode)
        client = Client(sv_address, socket, logger)

        if command == "upload":
            client.upload(args.src, args.name, protocol)
        elif command == "download":
            client.download(args.dst, args.name, protocol)
        file.close()
