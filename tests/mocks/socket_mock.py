from lib.reliable_data_transfer.stop_and_wait.result import Result


class SocketMock:
    def __init__(self):
        self.recv_buffer = []
        self.closed = False
        self.timeout = False
        self.throw_timeout = False
        self.times_timeout_was_reset = 0
        self.address = ""
        self.port = 999
        self.r_address = ""
        self.r_port = 999
        self.wrong_address = False

    def bind(self, address):
        self.address = address[0]
        self.port = address[1]
        return

    def connect(self, address):
        self.r_address = address[0]
        self.r_port = address[1]
        return

    def send(self, data):
        return Result(False, self.recv_buffer.append(data))

    def sendto(self, data, _address_port):
        self.send(data)

    def recv(self, _buffer_size=0):
        if self.throw_timeout:
            self.throw_timeout = False
            raise TimeoutError()

        return self.recv_buffer.pop(0)

    def recvfrom(self, _buffer_size=0):
        recv = self.recv()

        if self.wrong_address:
            self.wrong_address = False
            return recv, ("", 999)
        return recv, ("127.0.0.1", 1234)

    def close(self):
        self.closed = True

    def settimeout(self, timeout):
        if timeout is None:
            self.times_timeout_was_reset += 1
        else:
            self.timeout = True

    def is_closed(self):
        return self.closed

    def timeout_was_set(self):
        return self.timeout_was_set

    def set_throw_timeout(self):
        self.throw_timeout = True

    def return_wrong_address(self):
        self.wrong_address = True

    def getsockname(self):
        return self.address, self.port
