#!/usr/bin/env python3
"""
Logging System
Provides comprehensive logging for debugging and audit trails.
"""

import logging
import sys
from datetime import datetime

from .config import get_project_paths


def setup_logger(
    name: str = "youtube_organizer",
    level: int = logging.INFO,
    log_to_file: bool = True,
    log_to_console: bool = True,
) -> logging.Logger:
    """
    Set up a logger with file and console handlers.

    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_to_file: Whether to log to file
        log_to_console: Whether to log to console

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Clear existing handlers
    logger.handlers.clear()

    # Create formatters
    detailed_formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_formatter = logging.Formatter("%(levelname)-8s | %(message)s")

    # File handler
    if log_to_file:
        paths = get_project_paths()
        log_dir = paths["logs"]

        # Create dated log file
        date_str = datetime.now().strftime("%Y%m%d")
        log_file = log_dir / f"{name}_{date_str}.log"

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)  # File gets everything
        file_handler.setFormatter(detailed_formatter)
        logger.addHandler(file_handler)

    # Console handler
    if log_to_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

    return logger


def get_logger(name: str = "youtube_organizer") -> logging.Logger:
    """Get an existing logger or create a new one."""
    logger = logging.getLogger(name)

    # If logger has no handlers, set it up
    if not logger.handlers:
        return setup_logger(name)

    return logger


class OperationLogger:
    """
    Context manager for logging operations with timing and status.

    Usage:
        with OperationLogger(logger, "Processing videos") as op:
            # do work
            op.add_detail("processed", 50)
    """

    def __init__(self, logger: logging.Logger, operation: str):
        self.logger = logger
        self.operation = operation
        self.start_time = None
        self.details = {}
        self.success = True
        self.error = None

    def __enter__(self):
        self.start_time = datetime.now()
        self.logger.info(f"Starting: {self.operation}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = (datetime.now() - self.start_time).total_seconds()

        if exc_type is not None:
            self.success = False
            self.error = str(exc_val)
            self.logger.error(f"Failed: {self.operation} ({elapsed:.2f}s) - {self.error}")
            return False  # Re-raise the exception

        details_str = ", ".join(f"{k}={v}" for k, v in self.details.items())
        if details_str:
            self.logger.info(f"Completed: {self.operation} ({elapsed:.2f}s) - {details_str}")
        else:
            self.logger.info(f"Completed: {self.operation} ({elapsed:.2f}s)")

        return False

    def add_detail(self, key: str, value):
        """Add a detail to be logged on completion."""
        self.details[key] = value


class QuotaTracker:
    """
    Track YouTube API quota usage.

    YouTube API quotas (approximate):
    - Read operations: 1 unit
    - Write operations: 50 units
    - Video upload: 1600 units
    - Daily limit: 10,000 units (default)
    """

    COSTS = {
        "list": 1,
        "insert": 50,
        "update": 50,
        "delete": 50,
        "search": 100,
    }

    def __init__(self, daily_limit: int = 10000):
        self.daily_limit = daily_limit
        self.used = 0
        self.operations = []
        self.start_date = datetime.now().date()

    def record(self, operation: str, count: int = 1):
        """Record API operation(s)."""
        # Reset if new day
        if datetime.now().date() != self.start_date:
            self.used = 0
            self.operations = []
            self.start_date = datetime.now().date()

        cost = self.COSTS.get(operation, 1) * count
        self.used += cost
        self.operations.append(
            {
                "operation": operation,
                "count": count,
                "cost": cost,
                "timestamp": datetime.now().isoformat(),
            }
        )

    @property
    def remaining(self) -> int:
        """Get remaining quota."""
        return max(0, self.daily_limit - self.used)

    @property
    def usage_percent(self) -> float:
        """Get usage as percentage."""
        return (self.used / self.daily_limit) * 100

    def can_perform(self, operation: str, count: int = 1) -> bool:
        """Check if operation can be performed within quota."""
        cost = self.COSTS.get(operation, 1) * count
        return self.used + cost <= self.daily_limit

    def get_summary(self) -> dict:
        """Get quota usage summary."""
        return {
            "used": self.used,
            "remaining": self.remaining,
            "percent_used": round(self.usage_percent, 2),
            "daily_limit": self.daily_limit,
            "operation_count": len(self.operations),
            "date": self.start_date.isoformat(),
        }


if __name__ == "__main__":
    # Test logging
    logger = setup_logger(level=logging.DEBUG)

    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")

    with OperationLogger(logger, "Test operation") as op:
        op.add_detail("items", 100)
        op.add_detail("status", "success")

    # Test quota tracker
    tracker = QuotaTracker()
    tracker.record("list", 10)
    tracker.record("insert", 5)
    print(f"\nQuota: {tracker.get_summary()}")
