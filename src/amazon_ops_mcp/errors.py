from __future__ import annotations

from enum import StrEnum


class ErrorCode(StrEnum):
    INVALID_REQUEST = "INVALID_REQUEST"
    DATE_RANGE_EXCEEDED = "DATE_RANGE_EXCEEDED"
    FUTURE_DATE_NOT_ALLOWED = "FUTURE_DATE_NOT_ALLOWED"
    TOOL_NOT_ALLOWED = "TOOL_NOT_ALLOWED"
    N8N_UNAVAILABLE = "N8N_UNAVAILABLE"
    N8N_TIMEOUT = "N8N_TIMEOUT"
    UPSTREAM_REJECTED = "UPSTREAM_REJECTED"
    RESPONSE_SCHEMA_VIOLATION = "RESPONSE_SCHEMA_VIOLATION"


class SafeServiceError(Exception):
    def __init__(self, code: ErrorCode) -> None:
        self.code = code
        super().__init__(code.value)
