from __future__ import annotations

import asyncio
import re
from collections.abc import Mapping
from typing import Any, TypeVar

import httpx

from .errors import ErrorCode, SafeServiceError
from .models import SafeResponse

RAW_NAME_FIELDS = frozenset({
    "owner_name", "manager_name", "responsible_name", "responsible_person_name",
    "shop_name", "store_name", "supplier_name", "vendor_name", "factory_name",
})
SECRET_FIELDS = frozenset({
    "password", "token", "access_token", "refresh_token", "secret", "client_secret",
    "api_key", "authorization", "cookie", "session_cookie", "private_key", "x_mcp_key",
    "profile_id", "profile_ids",
})
FORBIDDEN_RESPONSE_FIELDS = RAW_NAME_FIELDS | SECRET_FIELDS
RETRYABLE_STATUS_CODES = frozenset({429, 502, 503, 504})
ResponseModel = TypeVar("ResponseModel", bound=SafeResponse)
NORMALIZED_FORBIDDEN_RESPONSE_FIELDS = frozenset(re.sub(r"[^a-z0-9]", "", field.lower()) for field in FORBIDDEN_RESPONSE_FIELDS)


def _normalize_field_name(field_name: object) -> str:
    return re.sub(r"[^a-z0-9]", "", str(field_name).lower())


def _contains_forbidden_field(value: Any) -> bool:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            if _normalize_field_name(key) in NORMALIZED_FORBIDDEN_RESPONSE_FIELDS or _contains_forbidden_field(nested):
                return True
    elif isinstance(value, list):
        return any(_contains_forbidden_field(item) for item in value)
    return False


class N8nClient:
    def __init__(self, webhook_url: str, internal_token: str, timeout_seconds: float, client: httpx.AsyncClient | None = None) -> None:
        self._webhook_url = webhook_url
        self._headers = {"Content-Type": "application/json", "X-Internal-Token": internal_token}
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=httpx.Timeout(timeout_seconds))

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def call(self, payload: dict[str, Any], response_model: type[ResponseModel]) -> ResponseModel:
        for attempt in range(3):
            try:
                response = await self._client.post(self._webhook_url, json=payload, headers=self._headers)
            except httpx.TimeoutException as exc:
                if attempt < 2:
                    await asyncio.sleep(0.1 * (2**attempt))
                    continue
                raise SafeServiceError(ErrorCode.N8N_TIMEOUT) from exc
            except httpx.TransportError as exc:
                if attempt < 2:
                    await asyncio.sleep(0.1 * (2**attempt))
                    continue
                raise SafeServiceError(ErrorCode.N8N_UNAVAILABLE) from exc

            if response.status_code in RETRYABLE_STATUS_CODES:
                if attempt < 2:
                    await asyncio.sleep(0.1 * (2**attempt))
                    continue
                raise SafeServiceError(ErrorCode.N8N_UNAVAILABLE)
            if response.status_code >= 400:
                raise SafeServiceError(ErrorCode.UPSTREAM_REJECTED)
            try:
                raw = response.json()
            except ValueError as exc:
                raise SafeServiceError(ErrorCode.RESPONSE_SCHEMA_VIOLATION) from exc
            if _contains_forbidden_field(raw):
                raise SafeServiceError(ErrorCode.RESPONSE_SCHEMA_VIOLATION)
            try:
                return response_model.model_validate(raw)
            except Exception as exc:
                raise SafeServiceError(ErrorCode.RESPONSE_SCHEMA_VIOLATION) from exc
        raise SafeServiceError(ErrorCode.N8N_UNAVAILABLE)
