import sys


DEFAULT_ID = "..."


class Logger:
    def __init__(self, output=sys.stdout, log_id=DEFAULT_ID, debug=False):
        self._output = output
        self.log_id = log_id
        self.debug = debug

    def log(self, text):
        self._output.write(f"[{self.log_id}] {text}\n")

        if self.debug:
            self._output.flush()

    def flush_logs(self):
        self._output.flush()
