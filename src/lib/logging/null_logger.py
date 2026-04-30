import os


class NullLogger:
    def __init__(self):
        self.log_id = "NULL"
        self.output = open(os.devnull, 'w')
        self.debug = False

    def log(self, text):
        pass

    def flush_logs(self):
        pass
