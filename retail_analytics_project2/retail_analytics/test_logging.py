import logging
import os
import tempfile
import unittest

import repository  # noqa: F401  (adds the silent default handler, as the real app does)
from logging_config import setup_logging


class LoggingTests(unittest.TestCase):
    def test_processing_errors_reach_the_log_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sub", "retail.log")
            logger = setup_logging(path)
            try:
                logging.getLogger("retail.loader").warning("sales.csv | Row 3: Unknown product ID P9.")
                for h in logger.handlers:
                    h.flush()
                with open(path, encoding="utf-8") as f:
                    text = f.read()
                self.assertIn("WARNING", text)
                self.assertIn("Unknown product ID P9", text)
            finally:
                for h in list(logger.handlers):
                    if isinstance(h, logging.FileHandler):
                        h.close()
                        logger.removeHandler(h)


if __name__ == "__main__":
    unittest.main()
