"""Centralized logging configuration for the Asset Optimizer add-on.

A single named logger is used across every module so that all output is
consistently formatted and can be toggled from the add-on preferences.
"""

from __future__ import annotations

import logging
import sys

LOGGER_NAME = "asset_optimizer"

_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
}


def get_logger() -> logging.Logger:
    """Return the shared add-on logger, configuring it once on first use."""
    logger = logging.getLogger(LOGGER_NAME)
    if not logger.handlers:
        handler = logging.StreamHandler(stream=sys.stdout)
        formatter = logging.Formatter(
            fmt="[%(name)s] %(levelname)-7s %(message)s",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        # Avoid duplicate emission through Blender's root logger.
        logger.propagate = False
    return logger


def set_level(level_name: str) -> None:
    """Set the shared logger level from a human readable name."""
    level = _LEVELS.get(level_name.upper(), logging.INFO)
    get_logger().setLevel(level)
