"""Centralized logging configuration for the Photogrammetry Cleanup add-on."""

from __future__ import annotations

import logging
import sys

LOGGER_NAME = "photogrammetry_cleanup"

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
        handler.setFormatter(logging.Formatter("[%(name)s] %(levelname)-7s %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger


def set_level(level_name: str) -> None:
    """Set the shared logger level from a human readable name."""
    get_logger().setLevel(_LEVELS.get(level_name.upper(), logging.INFO))
