import argparse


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
            default="127.0.0.1",
            help="server IP address",
        )

        self._parser.add_argument(
            "-p", "--port",
            type=int,
            default=35000,
            help="server port",
        )

        self._parser.add_argument(
            "-n", "--name",
            required=True,
            help="file name",
        )

        self._parser.add_argument(
            "-r", "--protocol",
            default="saw",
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

    def parse(self):
        return self._parser.parse_args()
