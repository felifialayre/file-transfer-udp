import argparse

from lib.logging.logger import Logger
from lib.logging.mode import Mode
from socket import socket as skt, AF_INET, SOCK_DGRAM
from lib.server.server import Server


class ServerParser:
    def __init__(self):
        self._parser = argparse.ArgumentParser(
            prog="start-server",
            description="Start file transfer server",
        )

        self._add_args()

    def _add_args(self):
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
            help="service IP address",
        )

        self._parser.add_argument(
            "-p", "--port",
            type=int,
            required=True,
            help="service port",
        )

        self._parser.add_argument(
            "-s", "--storage",
            required=True,
            help="storage dir path",
        )

    def _parse(self):
        return self._parser.parse_args()

    @classmethod
    def parse_server(cls):
        args = ServerParser()._parse()
        file = open("logs/server.log", "w")

        if args.verbose:
            mode = Mode.TRACE
        elif args.quiet:
            mode = Mode.CRITICAL
        else:
            mode = Mode.INFO

        logger = Logger(file, log_id="SERVER", debug=False, mode=mode)
        socket = skt(AF_INET, SOCK_DGRAM)

        server = Server(
            (args.host,
             args.port),
            args.storage,
            socket,
            logger,
        )
        try:
            server.start()
        except KeyboardInterrupt:
            server.close()
            file.close()
