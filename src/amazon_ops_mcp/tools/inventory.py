from __future__ import annotations

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from ..errors import SafeServiceError
from ..service import ApprovedToolsService


def register_inventory_tool(mcp: FastMCP, service: ApprovedToolsService) -> None:
    @mcp.tool(name="get_inventory_health")
    async def get_inventory_health(marketplace: str, product_group: str | None = None, limit: int = 50) -> dict[str, object]:
        """Returns a security-filtered inventory-health report when n8n routing is configured."""
        try:
            result = await service.inventory({"marketplace": marketplace, "product_group": product_group, "limit": limit})
            return result.model_dump(mode="json")
        except SafeServiceError as exc:
            raise ToolError(exc.code.value) from exc
