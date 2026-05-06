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

        log_function_attr = getattr(logger, log_function)
        log_function_attr(self.text)
        text = self.buffer.pop()

        self.assertTrue(text.endswith(f"{self.text}\n"))
        self.assertIn(f"[{self.id:-^30}]", text)

    def assert_empty_log(self, mode, log_function):
        logger = Logger(self.buffer, self.id, mode=mode)

        log_function_attr = getattr(logger, log_function)
        log_function_attr(self.text)

        self.assertTrue(self.buffer.is_empty())

    def test1_logger_init(self):
        logger = Logger(self.buffer, self.id, True, Mode.CRITICAL, 3)

        self.assertEqual(self.buffer, logger.output)
        self.assertEqual(self.id, logger.log_id)
        self.assertTrue(logger.debug)
        self.assertEqual(Mode.CRITICAL, logger.mode)
        self.assertEqual(3, logger.init_time)

    def test2_logger_defaults(self):
        logger = Logger()

        self.assertEqual(sys.stdout, logger.output)
        self.assertEqual(DEFAULT_ID, logger.log_id)
        self.assertFalse(logger.debug)
        self.assertEqual(Mode.INFO, logger.mode)

    def test3_logger_id_too_long(self):
        with self.assertRaises(ValueError):
            Logger(self.buffer, log_id="A" * 31)

    def test4_from_logger(self):
        logger1 = Logger()
        logger2 = Logger.from_logger(self.id, logger1)

        self.assertEqual(logger1.output, logger2.output)
        self.assertEqual(logger1.debug, logger2.debug)
        self.assertEqual(logger1.mode, logger2.mode)
        self.assertEqual(logger1.init_time, logger2.init_time)
        self.assertEqual(self.id, logger2.log_id)

    def test5_log_writes_text(self):
        self.assert_log(Mode.INFO, "_log")

    def test6_log_flushes_when_debug(self):
        logger = Logger(self.buffer, debug=True)

        logger._log(self.text)

        self.assertTrue(self.buffer.was_flushed())

    def test7_flush_logs(self):
        logger = Logger(self.buffer)

        logger.flush_logs()

        self.assertTrue(self.buffer.was_flushed())

    def test8_log_critical_always_logs(self):
        self.assert_log(Mode.CRITICAL, "log_critical")
        self.assert_log(Mode.INFO, "log_critical")
        self.assert_log(Mode.TRACE, "log_critical")

    def test9_log_info_does_not_log_critical(self):
        self.assert_empty_log(Mode.CRITICAL, "log_info")
        self.assert_log(Mode.INFO, "log_info")
        self.assert_log(Mode.TRACE, "log_info")

    def test10_log_trace_only_logs_trace(self):
        self.assert_empty_log(Mode.CRITICAL, "log_trace")
        self.assert_empty_log(Mode.INFO, "log_trace")
        self.assert_log(Mode.TRACE, "log_trace")
