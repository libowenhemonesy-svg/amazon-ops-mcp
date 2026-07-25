import httpx
import pytest
from pydantic import Field

from amazon_ops_mcp.errors import ErrorCode, SafeServiceError
from amazon_ops_mcp.models import SafeAdCampaignResponse, SafeResponse, StrictModel
from amazon_ops_mcp.n8n_client import N8nClient
from tests.conftest import campaign_response_payload


def client_with(handler):
    return N8nClient("http://n8n.test/webhook", "internal-token", 1, httpx.AsyncClient(transport=httpx.MockTransport(handler)))


class BusinessRecordForTest(StrictModel):
    sku: str = Field(min_length=1)
    asin: str = Field(min_length=1)
    purchase_cost: float = Field(ge=0)
    cost: float = Field(ge=0)
    profit_rate: float
    margin: float


class BusinessResponseForTest(SafeResponse):
    data: list[BusinessRecordForTest]


@pytest.mark.asyncio
async def test_valid_whitelist_response_passes():
    async def handler(request):
        assert request.headers["X-Internal-Token"] == "internal-token"
        return httpx.Response(200, json=campaign_response_payload())
    client = client_with(handler)
    result = await client.call({"tool_name": "get_ad_campaign_report"}, SafeAdCampaignResponse)
    assert result.request_id == "REQ-test-1"


@pytest.mark.asyncio
@pytest.mark.parametrize("field", [
    "shop_name", "owner_name", "supplier_name", "api_key", "access_token", "password", "authorization", "profile_id",
    "shopName", "supplierName", "SupplierName", "supplier-name", "accessToken", "apiKey", "api-key",
])
async def test_raw_names_and_credentials_are_rejected(field):
    async def handler(request):
        body = campaign_response_payload()
        body["data"][0][field] = None
        return httpx.Response(200, json=body)
    with pytest.raises(SafeServiceError, match=ErrorCode.RESPONSE_SCHEMA_VIOLATION):
        await client_with(handler).call({}, SafeAdCampaignResponse)


@pytest.mark.asyncio
async def test_explicitly_declared_business_fields_are_not_globally_blocked():
    async def handler(request):
        return httpx.Response(200, json={
            "request_id": "REQ-business-1",
            "status": "success",
            "data": [{"sku": "DEMO-SKU", "asin": "DEMOASIN", "purchase_cost": 1.0, "cost": 1.0, "profit_rate": 0.2, "margin": 0.2}],
        })

    result = await client_with(handler).call({}, BusinessResponseForTest)
    assert result.data[0].sku == "DEMO-SKU"


@pytest.mark.asyncio
async def test_non_json_is_rejected():
    async def handler(request):
        return httpx.Response(200, text="not json")
    with pytest.raises(SafeServiceError, match=ErrorCode.RESPONSE_SCHEMA_VIOLATION):
        await client_with(handler).call({}, SafeAdCampaignResponse)


@pytest.mark.asyncio
async def test_timeout_returns_safe_error():
    attempts = 0
    async def handler(request):
        nonlocal attempts
        attempts += 1
        raise httpx.ReadTimeout("timeout", request=request)
    with pytest.raises(SafeServiceError, match=ErrorCode.N8N_TIMEOUT):
        await client_with(handler).call({}, SafeAdCampaignResponse)
    assert attempts == 3


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [401, 403])
async def test_client_errors_are_not_retried(status):
    attempts = 0
    async def handler(request):
        nonlocal attempts
        attempts += 1
        return httpx.Response(status)
    with pytest.raises(SafeServiceError, match=ErrorCode.UPSTREAM_REJECTED):
        await client_with(handler).call({}, SafeAdCampaignResponse)
    assert attempts == 1


@pytest.mark.asyncio
async def test_503_is_retried_three_times():
    attempts = 0
    async def handler(request):
        nonlocal attempts
        attempts += 1
        return httpx.Response(503)
    with pytest.raises(SafeServiceError, match=ErrorCode.N8N_UNAVAILABLE):
        await client_with(handler).call({}, SafeAdCampaignResponse)
    assert attempts == 3
