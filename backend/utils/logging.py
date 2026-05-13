"""Logging utilities."""
import sys
from loguru import logger
from pathlib import Path


def setup_logging(level: str = "DEBUG", log_file: str = None):
    """Setup application logging."""
    logger.remove()

    # Console output
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=level,
        colorize=True
    )

    # File output
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        logger.add(
            log_file,
            rotation="10 MB",
            retention="7 days",
            compression="zip",
            level=level,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}"
        )

    return logger


def get_logger(name: str = __name__):
    """Get a logger instance."""
    return logger.bind(name=name)