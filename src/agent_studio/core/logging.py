import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any, Dict

# ANSI escape codes for colorized console logging
COLORS = {
    "DEBUG": "\033[36m",  # Cyan
    "INFO": "\033[32m",  # Green
    "WARNING": "\033[33m",  # Yellow
    "ERROR": "\033[31m",  # Red
    "CRITICAL": "\033[41m\033[37m",  # Red background, white text
    "RESET": "\033[0m",
}


class ColorizedConsoleFormatter(logging.Formatter):
    """Formats log records with colorized labels for console output."""

    def format(self, record: logging.LogRecord) -> str:
        level_name = record.levelname
        color = COLORS.get(level_name, COLORS["RESET"])
        reset = COLORS["RESET"]

        # Colorize the level name block
        colorized_level = f"{color}[{level_name:^8}]{reset}"
        timestamp = datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat()

        message = record.getMessage()
        return (
            f"{timestamp} {colorized_level} ({record.name}:{record.lineno}) - {message}"
        )


class JSONFileFormatter(logging.Formatter):
    """Formats log records as structured JSON for file output."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry: Dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(
                record.created, tz=timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.name,
            "line": record.lineno,
        }

        # Include any extra attributes attached to the LogRecord
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            log_entry["extra"] = record.extra

        return json.dumps(log_entry)


def setup_global_logger(
    name: str = "agent_studio", log_file_path: str = "data/logs/agent_studio.log"
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Avoid duplicate handlers if setup is called multiple times
    if logger.hasHandlers():
        logger.handlers.clear()

    # Ensure log directories exist
    import os

    os.makedirs(os.path.dirname(log_file_path), exist_ok=True)

    # 1. Console Handler (Colorized Text)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(ColorizedConsoleFormatter())
    logger.addHandler(console_handler)

    # 2. File Handler (JSON Format)
    file_handler = logging.FileHandler(log_file_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(JSONFileFormatter())
    logger.addHandler(file_handler)

    return logger


# Instantiated global logger instance — path driven by app.yaml via settings
from agent_studio.core.config import settings

logger = setup_global_logger(log_file_path=settings.LOG_FILE_PATH)
