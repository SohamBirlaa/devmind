# app/core/logger.py

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from app.core.config import settings


class _MaxLevelFilter(logging.Filter):
    """
    Allows log records at or below a specified maximum level.

    Used to cap app.log at WARNING so ERROR and CRITICAL records
    are written exclusively to error.log without duplication.
    """

    def __init__(self, max_level: int) -> None:
        super().__init__()
        self.max_level = max_level

    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno <= self.max_level


def _build_logger() -> logging.Logger:
    """
    Build and configure the DevMind application logger.

    Outputs to:
    - stdout (console)          — all levels
    - logs/app.log (rotating)   — DEBUG, INFO, WARNING
    - logs/error.log (rotating) — ERROR, CRITICAL
    """

    log_level = logging.DEBUG if settings.APP_ENV == "development" else logging.INFO

    # ── Formatter ─────────────────────────────────────────────────
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # ── Console Handler ───────────────────────────────────────────
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)

    # ── Log Directory ─────────────────────────────────────────────
    # __file__ = backend/app/core/logger.py
    # parents[0] = backend/app/core
    # parents[1] = backend/app
    # parents[2] = backend          ← correct base
    logs_dir = Path(__file__).resolve().parents[2] / "logs"
    logs_dir.mkdir(exist_ok=True)

    # ── app.log Handler — DEBUG / INFO / WARNING ──────────────────
    app_file_handler = RotatingFileHandler(
        filename=logs_dir / "app.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    app_file_handler.setFormatter(formatter)
    app_file_handler.setLevel(log_level)
    # Cap at WARNING — ERROR and CRITICAL go to error.log only
    app_file_handler.addFilter(_MaxLevelFilter(logging.WARNING))

    # ── error.log Handler — ERROR / CRITICAL ─────────────────────
    error_file_handler = RotatingFileHandler(
        filename=logs_dir / "error.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    error_file_handler.setFormatter(formatter)
    error_file_handler.setLevel(logging.ERROR)

    # ── Logger Assembly ───────────────────────────────────────────
    logger = logging.getLogger("devmind")
    logger.setLevel(log_level)
    logger.addHandler(console_handler)
    logger.addHandler(app_file_handler)
    logger.addHandler(error_file_handler)
    logger.propagate = False

    return logger


# Module-level singleton. Import `logger` directly everywhere.
logger = _build_logger()