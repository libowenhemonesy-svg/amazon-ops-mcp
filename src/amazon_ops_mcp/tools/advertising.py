from __future__ import annotations

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from ..errors import SafeServiceError
from ..service import ApprovedToolsService


def register_advertising_tools(mcp: FastMCP, service: ApprovedToolsService) -> None:
    def values(marketplace: str, start_date: str, end_date: str, limit: int, page: int, sort_field: str, sort_type: str) -> dict[str, object]:
        return {"marketplace": marketplace, "start_date": start_date, "end_date": end_date, "limit": limit, "page": page, "sort_field": sort_field, "sort_type": sort_type}

    def tool(name: str):
        async def handler(marketplace: str, start_date: str, end_date: str, sort_field: str, sort_type: str, limit: int = 10, page: int = 1) -> dict[str, object]:
            try:
                result = await service.advertising(name, values(marketplace, start_date, end_date, limit, page, sort_field, sort_type))
                return result.model_dump(mode="json")
            except SafeServiceError as exc:
                raise ToolError(exc.code.value) from exc
        handler.__name__ = name
        handler.__doc__ = "Returns a security-filtered advertising report for an approved marketplace and date range."
        mcp.tool(name=name)(handler)

    for name in ("get_ad_campaign_report", "get_ad_keyword_report", "get_ad_targeting_report"):
        tool(name)
