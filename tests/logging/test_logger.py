import unittest
import sys
from src.lib.logging.logger import Logger, DEFAULT_ID
from tests.mocks.buffer import Buffer


class TestLogger(unittest.TestCase):
    def setUp(self):
        self.buffer = Buffer()
        self.id = "1"
        self.text = "hello"

    def test1_logger_init(self):
        logger = Logger(self.buffer, self.id, True)

        self.assertEqual(self.buffer, logger._output)
        self.assertEqual(self.id, logger.log_id)
        self.assertTrue(logger.debug)

    def test2_logger_defaults(self):
        logger = Logger()

        self.assertEqual(sys.stdout, logger._output)
        self.assertEqual(DEFAULT_ID, logger.log_id)
        self.assertFalse(logger.debug)

    def test3_log_writes_text(self):
        logger = Logger(self.buffer, self.id)

        logger.log(self.text)
        text = self.buffer.pop()

        self.assertEqual(f"[{self.id}] {self.text}\n", text)

    def test4_log_flushes_when_debug(self):
        logger = Logger(self.buffer, debug=True)

        logger.log(self.text)

        self.assertTrue(self.buffer.was_flushed())

    def test5_flush_logs(self):
        logger = Logger(self.buffer)

        logger.flush_logs()

        self.assertTrue(self.buffer.was_flushed())
