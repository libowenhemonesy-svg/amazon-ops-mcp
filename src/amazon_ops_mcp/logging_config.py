from __future__ import annotations

import logging


ALLOWED_LOG_KEYS = {"request_id", "tool_name", "status", "duration_ms", "row_count", "error_code"}


class SafeLogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        parts = []
        for key in sorted(ALLOWED_LOG_KEYS):
            value = getattr(record, key, None)
            if value is not None:
                parts.append(f"{key}={value}")
        return " ".join(parts) or "status=event"


def configure_logging(level: str) -> logging.Logger:
    logger = logging.getLogger("amazon_ops_mcp")
    logger.handlers.clear()
    handler = logging.StreamHandler()
    handler.setFormatter(SafeLogFormatter())
    logger.addHandler(handler)
    logger.setLevel(level.upper())
    logger.propagate = False
    return logger
