from enum import Enum
from src.lib.stop_and_wait.saw_socket import SAWSocket


class Protocol(Enum):
    SAW = 0
    GBN = 1

    def to_bytes(self):
        return self.value.to_bytes(1)

    def wrap_socket(self, socket, mtu, timeout, logger):
        match self:
            case Protocol.SAW:
                return SAWSocket(socket, mtu, timeout, logger)
            case Protocol.GBN:
                pass
        return None
