"""
Logging setup for the trading bot.
Writes structured logs to both console (INFO) and a rotating log file (DEBUG).
"""

import logging
import logging.handlers
import os


def setup_logging(log_dir: str = "logs", log_level_file: int = logging.DEBUG, log_level_console: int = logging.INFO) -> None:
    """
    Configure root logger with:
    - Console handler  → INFO and above, human-readable
    - RotatingFileHandler → DEBUG and above, structured for audit trail
    """
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, "trading_bot.log")

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)  # Capture everything; handlers filter

    # ── Console ──────────────────────────────────────────────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level_console)
    console_handler.setFormatter(
        logging.Formatter("%(levelname)-8s %(message)s")
    )

    # ── File (rotating, max 5 MB × 3 backups) ────────────────────────────
    file_handler = logging.handlers.RotatingFileHandler(
        log_path, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(log_level_file)
    file_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
        )
    )

    # Avoid duplicate handlers if called multiple times
    if not root_logger.handlers:
        root_logger.addHandler(console_handler)
        root_logger.addHandler(file_handler)
    else:
        root_logger.handlers.clear()
        root_logger.addHandler(console_handler)
        root_logger.addHandler(file_handler)

    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)
