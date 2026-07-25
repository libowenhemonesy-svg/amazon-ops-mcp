from __future__ import annotations

import logging
import time
from typing import Any

from pydantic import ValidationError

from .errors import ErrorCode, SafeServiceError
from .models import AdvertisingQuery, InventoryQuery, SafeResponse
from .n8n_client import N8nClient

ADVERTISING_TOOLS = frozenset({"get_ad_campaign_report", "get_ad_keyword_report", "get_ad_targeting_report"})


class ApprovedToolsService:
    def __init__(self, client: N8nClient, logger: logging.Logger) -> None:
        self._client = client
        self._logger = logger

    async def advertising(self, tool_name: str, values: dict[str, Any]) -> SafeResponse:
        if tool_name not in ADVERTISING_TOOLS:
            raise SafeServiceError(ErrorCode.TOOL_NOT_ALLOWED)
        try:
            query = AdvertisingQuery.model_validate(values)
        except SafeServiceError:
            raise
        except ValidationError as exc:
            raise SafeServiceError(ErrorCode.INVALID_REQUEST) from exc
        payload = query.model_dump(mode="json")
        payload["tool_name"] = tool_name
        payload["length"] = payload.pop("limit")
        return await self._execute(tool_name, payload)

    async def inventory(self, values: dict[str, Any]) -> SafeResponse:
        try:
            query = InventoryQuery.model_validate(values)
        except ValidationError as exc:
            raise SafeServiceError(ErrorCode.INVALID_REQUEST) from exc
        payload = query.model_dump(mode="json")
        payload["tool_name"] = "get_inventory_health"
        payload["length"] = payload.pop("limit")
        return await self._execute("get_inventory_health", payload)

    async def _execute(self, tool_name: str, payload: dict[str, Any]) -> SafeResponse:
        started = time.perf_counter()
        try:
            result = await self._client.call(payload)
        except SafeServiceError as exc:
            self._logger.info("", extra={"tool_name": tool_name, "status": "error", "duration_ms": int((time.perf_counter()-started)*1000), "error_code": exc.code.value})
            raise
        self._logger.info("", extra={"request_id": result.request_id, "tool_name": tool_name, "status": "success", "duration_ms": int((time.perf_counter()-started)*1000), "row_count": len(result.data)})
        return result
