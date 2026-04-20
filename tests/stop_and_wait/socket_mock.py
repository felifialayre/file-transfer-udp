class SocketMock:
    def __init__(self):
        self.recv_buffer = []
        self.closed = False
        self.timeout = False
        self.throw_timeout = False
        self.times_timeout_was_reset = 0

    def send(self, data):
        self.recv_buffer.append(data)

    def recv(self, _buffer_size=0):
        if self.throw_timeout:
            self.throw_timeout = False
            raise TimeoutError()

        return self.recv_buffer.pop(0)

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
