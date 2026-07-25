import pytest
from pydantic import ValidationError

from amazon_ops_mcp.models import (
    SafeAdCampaignResponse,
    SafeAdKeywordResponse,
    SafeAdTargetingResponse,
)
from tests.conftest import campaign_response_payload, keyword_response_payload, targeting_response_payload


REPORT_CASES = [
    (SafeAdCampaignResponse, campaign_response_payload, "campaign_name", "keyword"),
    (SafeAdKeywordResponse, keyword_response_payload, "keyword", "targeting"),
    (SafeAdTargetingResponse, targeting_response_payload, "targeting", "keyword"),
]


@pytest.mark.parametrize(("response_model", "payload_factory", "own_field", "other_report_field"), REPORT_CASES)
def test_each_advertising_response_model_accepts_only_its_own_safe_payload(response_model, payload_factory, own_field, other_report_field):
    response = response_model.model_validate(payload_factory())
    assert getattr(response.data[0], own_field)
    assert not hasattr(response.data[0], other_report_field)


@pytest.mark.parametrize(("response_model", "payload_factory", "_", "other_report_field"), REPORT_CASES)
def test_each_advertising_response_model_rejects_another_reports_field(response_model, payload_factory, _, other_report_field):
    payload = payload_factory()
    payload["data"][0][other_report_field] = "other-report-value"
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


@pytest.mark.parametrize("obsolete_code_field", ["campaign_code", "keyword_code", "targeting_code"])
@pytest.mark.parametrize(("response_model", "payload_factory", "_", "__"), REPORT_CASES)
def test_each_advertising_response_model_rejects_obsolete_report_codes(response_model, payload_factory, _, __, obsolete_code_field):
    payload = payload_factory()
    payload["data"][0][obsolete_code_field] = "obsolete"
    with pytest.raises(ValidationError):
        response_model.model_validate(payload)


@pytest.mark.parametrize(("response_model", "payload_factory", "_", "__"), REPORT_CASES)
def test_each_advertising_response_model_accepts_optional_pseudonym_codes(response_model, payload_factory, _, __):
    payload = payload_factory()
    payload["data"][0].update({"owner_code": "OWNER_A1B2C3D4", "shop_code": "SHOP_A1B2C3D4", "supplier_code": "SUPPLIER_A1B2C3D4"})
    response_model.model_validate(payload)


@pytest.mark.parametrize("raw_name_field", ["owner_name", "manager_name", "shop_name", "store_name", "supplier_name", "vendor_name", "factory_name"])
@pytest.mark.parametrize(("response_model", "payload_factory", "_", "__"), REPORT_CASES)
def test_each_advertising_response_model_rejects_raw_name_fields(response_model, payload_factory, _, __, raw_name_field):
    payload = payload_factory()
    payload["data"][0][raw_name_field] = "placeholder-name"
    with pytest.raises(ValidationError):
        response_model.model_validate(payload)


@pytest.mark.parametrize(("response_model", "payload_factory", "_", "__"), REPORT_CASES)
@pytest.mark.parametrize("invalid_code", ["OWNER_bad", "SHOP_123", "SUPPLIER_ABC"])
def test_each_advertising_response_model_rejects_invalid_pseudonym_codes(response_model, payload_factory, _, __, invalid_code):
    payload = payload_factory()
    field = invalid_code.split("_", 1)[0].lower() + "_code"
    payload["data"][0][field] = invalid_code
    with pytest.raises(ValidationError):
        response_model.model_validate(payload)
