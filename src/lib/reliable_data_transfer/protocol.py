from enum import Enum

from lib.logging.null_logger import NullLogger
from lib.reliable_data_transfer.go_back_n.gbn_socket import GBNSocket
from lib.reliable_data_transfer.stop_and_wait.saw_socket import SAWSocket


class Protocol(Enum):
    SAW = 0
    GBN = 1

    def to_bytes(self):
        return self.value.to_bytes(1)

    def wrap_socket(self, socket, logger=NullLogger()):
        match self:
            case Protocol.SAW:
                return SAWSocket(socket, logger=logger)
            case Protocol.GBN:
                return GBNSocket(socket, logger=logger)

    def to_string(self):
        match self:
            case Protocol.SAW:
                return "SAW"
            case Protocol.GBN:
                return "GBN"
