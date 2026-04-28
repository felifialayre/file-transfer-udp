import argparse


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
            default="127.0.0.1",
            help="service IP address",
        )

        self._parser.add_argument(
            "-p", "--port",
            type=int,
            default=35000,
            help="service port",
        )

        self._parser.add_argument(
            "-s", "--storage",
            default="storage/",
            help="storage dir path",
        )

    def parse(self):
        return self._parser.parse_args()
