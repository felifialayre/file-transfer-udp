from enum import Enum
from lib.stop_and_wait.saw_socket import SAWSocket


class Protocol(Enum):
    SAW = 0
    GBN = 1

    @classmethod
    def from_bytes(cls, data):
        return Protocol(int(data))

    def to_bytes(self):
        return self.value.to_bytes(1, byteorder='big')

    def wrap_socket(self, socket, mtu, timeout):
        match self.value:
            case self.SAW:
                SAWSocket(socket, mtu, timeout)
            case self.GBN:
                pass
