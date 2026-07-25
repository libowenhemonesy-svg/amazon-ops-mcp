import pytest
from pydantic import ValidationError

from amazon_ops_mcp.models import (
    SafeAdCampaignResponse,
    SafeAdKeywordResponse,
    SafeAdTargetingResponse,
)
from tests.conftest import campaign_response_payload, keyword_response_payload, targeting_response_payload


REPORT_CASES = [
    (SafeAdCampaignResponse, campaign_response_payload, "campaign_code", "keyword_code"),
    (SafeAdKeywordResponse, keyword_response_payload, "keyword_code", "targeting_code"),
    (SafeAdTargetingResponse, targeting_response_payload, "targeting_code", "campaign_code"),
]


@pytest.mark.parametrize(("response_model", "payload_factory", "own_field", "other_report_field"), REPORT_CASES)
def test_each_advertising_response_model_accepts_only_its_own_safe_payload(response_model, payload_factory, own_field, other_report_field):
    response = response_model.model_validate(payload_factory())
    assert getattr(response.data[0], own_field)
    assert not hasattr(response.data[0], other_report_field)


@pytest.mark.parametrize(("response_model", "payload_factory", "_", "other_report_field"), REPORT_CASES)
def test_each_advertising_response_model_rejects_another_reports_field(response_model, payload_factory, _, other_report_field):
    payload = payload_factory()
    payload["data"][0][other_report_field] = "X_A1B2C3D4"
    with pytest.raises(ValidationError):
        response_model.model_validate(payload)


@pytest.mark.parametrize(("response_model", "payload_factory", "_", "__"), REPORT_CASES)
def test_each_advertising_response_model_rejects_unknown_fields(response_model, payload_factory, _, __):
    payload = payload_factory()
    payload["data"][0]["unexpected"] = "value"
    with pytest.raises(ValidationError):
        response_model.model_validate(payload)


@pytest.mark.parametrize("sensitive_field", ["sku", "asin", "purchase_cost", "supplier", "token"])
@pytest.mark.parametrize(("response_model", "payload_factory", "_", "__"), REPORT_CASES)
def test_each_advertising_response_model_rejects_sensitive_fields(response_model, payload_factory, _, __, sensitive_field):
    payload = payload_factory()
    payload["data"][0][sensitive_field] = "blocked"
    with pytest.raises(ValidationError):
        response_model.model_validate(payload)
