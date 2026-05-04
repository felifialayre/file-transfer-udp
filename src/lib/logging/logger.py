import sys
from time import perf_counter

from lib.logging.mode import Mode


DEFAULT_ID = "..."


class Logger:
    def __init__(self, output=sys.stdout, log_id=DEFAULT_ID,
                 debug=False, mode=Mode.INFO):
        self.output = output
        self.log_id = log_id
        self.debug = debug
        self.mode = mode
        self._init_time = perf_counter()

    def _log(self, text):
        self.output.write(f"[{perf_counter() - self._init_time}][{self.log_id}] {text}\n")

        if self.debug:
            self.output.flush()

    def flush_logs(self):
        self.output.flush()

    def log_critical(self, text):
        self._log(text)

    def log_info(self, text):
        if self.mode >= Mode.INFO:
            self._log(text)

    def log_trace(self, text):
        if self.mode >= Mode.TRACE:
            self._log(text)
