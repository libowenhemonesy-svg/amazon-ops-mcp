import pytest
from pydantic import ValidationError

from amazon_ops_mcp.models import (
    SafeAdCampaignResponse,
    SafeAdKeywordResponse,
    SafeAdTargetingResponse,
)
from tests.conftest import safe_payload


@pytest.mark.parametrize("response_model", [SafeAdCampaignResponse, SafeAdKeywordResponse, SafeAdTargetingResponse])
def test_each_advertising_response_model_accepts_the_safe_schema(response_model):
    response = response_model.model_validate(safe_payload())
    assert response.request_id == "REQ-test-1"


@pytest.mark.parametrize("response_model", [SafeAdCampaignResponse, SafeAdKeywordResponse, SafeAdTargetingResponse])
def test_each_advertising_response_model_rejects_unknown_fields(response_model):
    payload = safe_payload()
    payload["data"][0]["unexpected"] = "value"
    with pytest.raises(ValidationError):
        response_model.model_validate(payload)
