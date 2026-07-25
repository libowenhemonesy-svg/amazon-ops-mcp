from __future__ import annotations

from datetime import date

from mcp.server.fastmcp import Context, FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from ..errors import SafeServiceError
from ..models import Marketplace, SortField, SortType
from ..service import ApprovedToolsService


def register_advertising_tools(mcp: FastMCP) -> None:
    def values(marketplace: Marketplace, start_date: date, end_date: date, limit: int, page: int, sort_field: SortField, sort_type: SortType) -> dict[str, object]:
        return {"marketplace": marketplace, "start_date": start_date, "end_date": end_date, "limit": limit, "page": page, "sort_field": sort_field, "sort_type": sort_type}

    async def execute(ctx: Context, tool_name: str, marketplace: Marketplace, start_date: date, end_date: date, sort_field: SortField, sort_type: SortType, limit: int, page: int) -> dict[str, object]:
        try:
            service: ApprovedToolsService = ctx.request_context.lifespan_context.service
            result = await service.advertising(tool_name, values(marketplace, start_date, end_date, limit, page, sort_field, sort_type))
            return result.model_dump(mode="json")
        except SafeServiceError as exc:
            raise ToolError(exc.code.value) from exc

    @mcp.tool(name="get_ad_campaign_report")
    async def get_ad_campaign_report(ctx: Context, marketplace: Marketplace, start_date: date, end_date: date, sort_field: SortField, sort_type: SortType, limit: int = 10, page: int = 1) -> dict[str, object]:
        """Return approved campaign-level ad performance, filtered to the requested marketplace and at most 31 days."""
        return await execute(ctx, "get_ad_campaign_report", marketplace, start_date, end_date, sort_field, sort_type, limit, page)

    @mcp.tool(name="get_ad_keyword_report")
    async def get_ad_keyword_report(ctx: Context, marketplace: Marketplace, start_date: date, end_date: date, sort_field: SortField, sort_type: SortType, limit: int = 10, page: int = 1) -> dict[str, object]:
        """Return approved keyword-level ad performance, filtered to the requested marketplace and at most 31 days."""
        return await execute(ctx, "get_ad_keyword_report", marketplace, start_date, end_date, sort_field, sort_type, limit, page)

    @mcp.tool(name="get_ad_targeting_report")
    async def get_ad_targeting_report(ctx: Context, marketplace: Marketplace, start_date: date, end_date: date, sort_field: SortField, sort_type: SortType, limit: int = 10, page: int = 1) -> dict[str, object]:
        """Return approved targeting-level ad performance, filtered to the requested marketplace and at most 31 days."""
        return await execute(ctx, "get_ad_targeting_report", marketplace, start_date, end_date, sort_field, sort_type, limit, page)
