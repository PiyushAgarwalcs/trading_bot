"""
logging_config.py
-----------------
Configures file and console logging for the trading bot.
Creates the logs/ directory if it does not already exist.
"""

import logging
import os
from pathlib import Path


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
LOG_DIR: Path = Path(__file__).resolve().parent.parent / "logs"
LOG_FILE: Path = LOG_DIR / "trading_bot.log"

LOG_FORMAT: str = (
    "[%(asctime)s] [%(levelname)-8s] [%(name)s] %(message)s"
)
DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"


# ---------------------------------------------------------------------------
# Setup function
# ---------------------------------------------------------------------------
def setup_logging(level: int = logging.DEBUG) -> logging.Logger:
    """
    Configure root logger with both file and console handlers.

    Args:
        level: The minimum logging level (default: DEBUG).

    Returns:
        The configured root Logger instance.
    """
    # Ensure logs directory exists
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    root_logger = logging.getLogger()

    # Avoid adding duplicate handlers on repeated calls
    if root_logger.handlers:
        return root_logger

    root_logger.setLevel(level)

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    # ── File handler ────────────────────────────────────────────────────────
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # ── Console handler (WARNING+ only to keep output clean) ────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    root_logger.info("Logging initialised. Log file: %s", LOG_FILE)
    return root_logger


def get_logger(name: str) -> logging.Logger:
    """
    Return a named child logger.  Call setup_logging() once at startup
    before using this helper.

    Args:
        name: Logger name (typically __name__ of the calling module).

    Returns:
        A named Logger instance.
    """
    return logging.getLogger(name)
