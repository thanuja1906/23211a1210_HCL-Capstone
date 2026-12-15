"""Central logging setup: processing errors and operations go to logs/retail.log."""
import logging
import os

LOG_FILE = os.path.join("logs", "retail.log")


def setup_logging(log_file=LOG_FILE, level=logging.INFO):
    root = logging.getLogger("retail")
    if any(isinstance(h, logging.FileHandler) for h in root.handlers):
        return root
    os.makedirs(os.path.dirname(log_file) or ".", exist_ok=True)
    handler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"))
    root.addHandler(handler)
    root.setLevel(level)
    root.propagate = False
    return root
