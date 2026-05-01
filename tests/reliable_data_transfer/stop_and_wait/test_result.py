import unittest
from lib.reliable_data_transfer.result import Result


class TestResult(unittest.TestCase):
    def test1_init(self):
        data = b"hello"
        result = Result(True, data)

        self.assertEqual(True, result.is_fin())
        self.assertEqual(data, result.data)

    def test2_defaults(self):
        result = Result(True)

        self.assertEqual(None, result.data)
