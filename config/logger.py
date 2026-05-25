"""Logging configuration for MediCare AI."""
import logging
import os


def get_logger(name: str) -> logging.Logger:
    """Get a configured logger."""
    level = os.getenv("LOG_LEVEL", "INFO")
    logging.basicConfig(
        level=getattr(logging, level),
        format="[%(asctime)s] %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    return logging.getLogger(name)
