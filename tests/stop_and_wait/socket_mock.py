class SocketMock:
    def __init__(self):
        self.recv_buffer = []
        self.closed = False
        self.timeout = False
        self.throw_timeout = False
        self.times_timeout_was_reset = 0

    def bind(self, *args):
        return

    def connect(self, *args):
        return

    def send(self, data):
        self.recv_buffer.append(data)

    def sendto(self, data, address_port):
        self.send(data)


    def recv(self, _buffer_size=0):
        if self.throw_timeout:
            self.throw_timeout = False
            raise TimeoutError()

        return self.recv_buffer.pop(0)

    def recvfrom(self, _buffer_size=0):
        if self.throw_timeout:
            self.throw_timeout = False
            raise TimeoutError

        return self.recv_buffer.pop(0), ('127.0.0.1', 1234)

    def close(self):
        self.closed = True

    def connect(self, *args):
        return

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
