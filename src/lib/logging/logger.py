import sys


DEFAULT_ID = "..."


class Logger:
    def __init__(self, output=sys.stdout, log_id=DEFAULT_ID, debug=False):
        self.output = output
        self.log_id = log_id
        self.debug = debug

    def log(self, text):
        self.output.write(f"[{self.log_id}] {text}\n")

        if self.debug:
            self.output.flush()

    def flush_logs(self):
        self.output.flush()
