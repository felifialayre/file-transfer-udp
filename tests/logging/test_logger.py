import unittest
import sys

from lib.logging.logger import Logger, DEFAULT_ID
from lib.logging.mode import Mode
from tests.mocks.buffer import Buffer


class TestLogger(unittest.TestCase):
    def setUp(self):
        self.buffer = Buffer()
        self.id = "1"
        self.text = "hello"

    def assert_log(self, mode, log_function):
        logger = Logger(self.buffer, self.id, mode=mode)

        log_function = getattr(logger, log_function)
        log_function(self.text)
        text = self.buffer.pop()

        self.assertEqual(f"[{self.id}] {self.text}\n", text[15:])

    def assert_empty_log(self, mode, log_function):
        logger = Logger(self.buffer, self.id, mode=mode)

        log_function = getattr(logger, log_function)
        log_function(self.text)

        self.assertTrue(self.buffer.is_empty())

    def test1_logger_init(self):
        logger = Logger(self.buffer, self.id, True)

        self.assertEqual(self.buffer, logger.output)
        self.assertEqual(self.id, logger.log_id)
        self.assertTrue(logger.debug)

    def test2_logger_defaults(self):
        logger = Logger()

        self.assertEqual(sys.stdout, logger.output)
        self.assertEqual(DEFAULT_ID, logger.log_id)
        self.assertFalse(logger.debug)

    def test3_log_writes_text(self):
        self.assert_log(Mode.INFO, "_log")

    def test4_log_flushes_when_debug(self):
        logger = Logger(self.buffer, debug=True)

        logger._log(self.text)

        self.assertTrue(self.buffer.was_flushed())

    def test5_flush_logs(self):
        logger = Logger(self.buffer)

        logger.flush_logs()

        self.assertTrue(self.buffer.was_flushed())

    def test6_log_critical_always_logs(self):
        self.assert_log(Mode.CRITICAL, "log_critical")
        self.assert_log(Mode.INFO, "log_critical")
        self.assert_log(Mode.TRACE, "log_critical")

    def test7_log_info_does_not_log_critical(self):
        self.assert_empty_log(Mode.CRITICAL, "log_info")
        self.assert_log(Mode.INFO, "log_info")
        self.assert_log(Mode.TRACE, "log_info")

    def test8_log_trace_only_logs_trace(self):
        self.assert_empty_log(Mode.CRITICAL, "log_trace")
        self.assert_empty_log(Mode.INFO, "log_trace")
        self.assert_log(Mode.TRACE, "log_trace")
