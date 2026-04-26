"""Logging utilities for AURA."""

import logging
import sys
from typing import Optional


def get_logger(name: str = "aura", level: Optional[str] = None) -> logging.Logger:
    """Get configured logger."""
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger  # Already configured

    # Set level
    if level:
        logger.setLevel(getattr(logging, level.upper()))
    else:
        logger.setLevel(logging.INFO)

    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger