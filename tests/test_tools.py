import httpx
import pytest
import json
from datetime import date, timedelta

from amazon_ops_mcp.logging_config import configure_logging
from amazon_ops_mcp.n8n_client import N8nClient
from amazon_ops_mcp.service import ApprovedToolsService
from tests.conftest import campaign_response_payload


@pytest.mark.asyncio
async def test_advertising_tool_builds_approved_n8n_payload():
    received = None
    async def handler(request):
        nonlocal received
        received = json.loads(request.content)
        return httpx.Response(200, json=campaign_response_payload())
    client = N8nClient("http://n8n.test/webhook", "token", 1, httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    service = ApprovedToolsService(client, configure_logging("INFO"))
    start_date = date.today() - timedelta(days=30)
    end_date = date.today()
    await service.advertising("get_ad_campaign_report", {"marketplace": "US", "start_date": str(start_date), "end_date": str(end_date), "limit": 10, "page": 1, "sort_field": "spend", "sort_type": "desc"})
    assert received == {"tool_name": "get_ad_campaign_report", "marketplace": "US", "start_date": str(start_date), "end_date": str(end_date), "length": 10, "page": 1, "sort_field": "spend", "sort_type": "desc"}
