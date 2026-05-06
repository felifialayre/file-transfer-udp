import os


class NullLogger:
    def __init__(self):
        self.log_id = "NULL"
        self.output = open(os.devnull, 'w')
        self.debug = False
        self.mode = 0
        self.init_time = 0

    def log(self, text):
        pass

    def flush_logs(self):
        pass

    def log_critical(self, text):
        pass

    def log_info(self, text):
        pass

    def log_trace(self, text):
        pass
