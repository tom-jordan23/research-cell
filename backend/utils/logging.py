"""
Structured logging for Research Cell.

Provides consistent logging format across all components.
"""

import logging
import sys
from datetime import datetime
from typing import Any

from config import settings


class CellFormatter(logging.Formatter):
    """Custom formatter with Cell branding and structure."""

    COLORS = {
        "DEBUG": "\033[36m",    # Cyan
        "INFO": "\033[32m",     # Green
        "WARNING": "\033[33m",  # Yellow
        "ERROR": "\033[31m",    # Red
        "CRITICAL": "\033[35m", # Magenta
        "RESET": "\033[0m",
    }

    def format(self, record: logging.LogRecord) -> str:
        # Add timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

        # Color coding for terminal
        color = self.COLORS.get(record.levelname, "")
        reset = self.COLORS["RESET"]

        # Format the message
        if hasattr(record, "operative"):
            operative = f"[{record.operative}]"
        else:
            operative = ""

        if hasattr(record, "job_id"):
            job_id = f"<{record.job_id}>"
        else:
            job_id = ""

        formatted = f"{timestamp} {color}{record.levelname:8}{reset} {operative:12} {job_id:10} {record.getMessage()}"

        # Add exception info if present
        if record.exc_info:
            formatted += "\n" + self.formatException(record.exc_info)

        return formatted


def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger for a component.

    Args:
        name: Logger name (usually module name)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(CellFormatter())

        # Set level based on environment
        level = logging.DEBUG if settings.debug else logging.INFO
        logger.setLevel(level)
        console_handler.setLevel(level)

        logger.addHandler(console_handler)

    return logger


class OperativeLogger:
    """
    Logger adapter for Cell operatives.

    Provides structured logging with operative context.
    """

    def __init__(self, operative: str, job_id: str | None = None):
        """
        Initialize operative logger.

        Args:
            operative: Operative codename (HANDLER, SCOUT, etc.)
            job_id: Optional job ID for context
        """
        self.operative = operative
        self.job_id = job_id
        self._logger = get_logger(f"cell.{operative.lower()}")

    def _log(self, level: int, message: str, **kwargs: Any) -> None:
        """Log with operative context."""
        extra = {
            "operative": self.operative,
            "job_id": self.job_id or "",
            **kwargs,
        }
        self._logger.log(level, message, extra=extra)

    def debug(self, message: str, **kwargs: Any) -> None:
        self._log(logging.DEBUG, message, **kwargs)

    def info(self, message: str, **kwargs: Any) -> None:
        self._log(logging.INFO, message, **kwargs)

    def warning(self, message: str, **kwargs: Any) -> None:
        self._log(logging.WARNING, message, **kwargs)

    def error(self, message: str, **kwargs: Any) -> None:
        self._log(logging.ERROR, message, **kwargs)

    def critical(self, message: str, **kwargs: Any) -> None:
        self._log(logging.CRITICAL, message, **kwargs)

    def with_job(self, job_id: str) -> "OperativeLogger":
        """Create a new logger with job context."""
        return OperativeLogger(self.operative, job_id)


# Pre-configured loggers for each operative
handler_log = OperativeLogger("HANDLER")
intake_log = OperativeLogger("INTAKE")
scout_log = OperativeLogger("SCOUT")
analyst_log = OperativeLogger("ANALYST")
verifier_log = OperativeLogger("VERIFIER")
archivist_log = OperativeLogger("ARCHIVIST")
redactor_log = OperativeLogger("REDACTOR")
sentinel_log = OperativeLogger("SENTINEL")

# General app logger
app_log = get_logger("cell.app")
