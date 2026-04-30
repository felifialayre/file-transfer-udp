class Buffer:
    def __init__(self):
        self._buffer = []
        self._flushed = False

    def write(self, data):
        self._buffer.append(data)

    def flush(self):
        self._flushed = True

    def pop(self):
        return self._buffer.pop(0)

    def was_flushed(self):
        return self._flushed

    def is_empty(self):
        return len(self._buffer) == 0
