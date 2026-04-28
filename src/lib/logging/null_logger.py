class NullLogger:
    def __init__(self):
        self.log_id = "NULL"
        self.output = None

    def log(self, text):
        pass

    def flush_logs(self):
        pass
