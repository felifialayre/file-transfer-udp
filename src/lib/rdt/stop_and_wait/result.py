class Result:
    def __init__(self, is_fin, data=None):
        self._is_fin = is_fin
        self.data = data

    def is_fin(self):
        return self._is_fin
