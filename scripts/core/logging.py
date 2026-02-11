"""Logging configuration for the Agent Builder application."""

import logging
import os


def configure_logging() -> None:
    """Configure application-wide logging from LOG_LEVEL env var (default INFO)."""
    level_name = os.environ.get("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )
