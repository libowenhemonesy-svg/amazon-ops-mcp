from datetime import date, timedelta

import httpx
import pytest
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from amazon_ops_mcp.main import create_server
from amazon_ops_mcp.n8n_client import N8nClient
from amazon_ops_mcp.settings import Settings
from tests.conftest import campaign_response_payload


class TrackingN8nClient(N8nClient):
    def __init__(self, response: dict):
        async def handler(_: httpx.Request) -> httpx.Response:
            return httpx.Response(200, json=response)

        super().__init__("http://n8n.test/webhook", "n8n-test-token", 1, httpx.AsyncClient(transport=httpx.MockTransport(handler)))
        self.closed = False

    async def close(self) -> None:
        self.closed = True
        await super().close()


def settings() -> Settings:
    return Settings(
        N8N_WEBHOOK_URL="http://n8n.test/webhook",
        N8N_INTERNAL_TOKEN="n8n-test-token",
        MCP_BEARER_TOKEN="mcp-test-token",
        MCP_HOST="127.0.0.1",
        MCP_PORT=8000,
        MCP_PUBLIC_URL="http://127.0.0.1:8000",
        MCP_ISSUER_URL="http://127.0.0.1:8000",
    )


@pytest.mark.asyncio
async def test_streamable_http_auth_tools_and_safe_response_rejection():
    clients: list[TrackingN8nClient] = []

    def factory(_: Settings) -> TrackingN8nClient:
        client = TrackingN8nClient(campaign_response_payload())
        clients.append(client)
        return client

    server = create_server(settings(), client_factory=factory)
    app = server.streamable_http_app()
    transport = httpx.ASGITransport(app=app)
    initialize = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}}}

    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8000") as raw_client:
            assert (await raw_client.post("/mcp", json=initialize)).status_code == 401
            assert (await raw_client.post("/mcp", json=initialize, headers={"Authorization": "Bearer wrong-token"})).status_code == 401

        async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8000", headers={"Authorization": "Bearer mcp-test-token"}) as authenticated_client:
            async with streamable_http_client("http://127.0.0.1:8000/mcp", http_client=authenticated_client) as (read_stream, write_stream, _):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    assert {tool.name for tool in tools.tools} == {"get_ad_campaign_report", "get_ad_keyword_report", "get_ad_targeting_report"}
                    result = await session.call_tool("get_ad_campaign_report", arguments={"marketplace": "US", "start_date": str(date.today() - timedelta(days=1)), "end_date": str(date.today()), "sort_field": "spend", "sort_type": "desc"})
                    assert result.isError is False

    assert clients[0].closed is True


@pytest.mark.asyncio
async def test_streamable_http_rejects_sensitive_n8n_response():
    body = campaign_response_payload()
    body["data"][0]["shop_name"] = "Demo Shop Name"
    server = create_server(settings(), client_factory=lambda _: TrackingN8nClient(body))
    app = server.streamable_http_app()

    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8000", headers={"Authorization": "Bearer mcp-test-token"}) as authenticated_client:
            async with streamable_http_client("http://127.0.0.1:8000/mcp", http_client=authenticated_client) as (read_stream, write_stream, _):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    result = await session.call_tool("get_ad_campaign_report", arguments={"marketplace": "US", "start_date": str(date.today() - timedelta(days=1)), "end_date": str(date.today()), "sort_field": "spend", "sort_type": "desc"})
                    assert result.isError is True
                    assert "RESPONSE_SCHEMA_VIOLATION" in result.content[0].text
                    assert "Demo Shop Name" not in result.content[0].text
