from enum import Enum

from src.stop_and_wait.saw_socket import SAWSocket


class Protocol(Enum):
    SAW = 0
    GBN = 1

    def wrap_socket(self, socket, mtu):
        match self.value:
            case SAW:
                SAWSocket(socket, mtu)