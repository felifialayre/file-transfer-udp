import sys
from time import perf_counter

from lib.logging.mode import Mode


DEFAULT_ID = "..."


class Logger:
    def __init__(self, output=sys.stdout, log_id=DEFAULT_ID,
                 debug=False, mode=Mode.INFO, init_time=perf_counter()):
        if len(log_id) > 30:
            raise ValueError(f"Log ID too long")

        self.output = output
        self.log_id = log_id
        self.debug = debug
        self.mode = mode
        self.init_time = init_time

    @classmethod
    def from_logger(cls, log_id, logger):
        return Logger(logger.output, log_id, logger.debug,
                      logger.mode, logger.init_time)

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

    def _log(self, text):
        display_id = f"{self.log_id:-^30}"[:30]

        elapsed_time = perf_counter() - self.init_time
        self.output.write(f"[{elapsed_time:.6f}] [{display_id}] {text}\n")

        if self.debug:
            self.output.flush()
