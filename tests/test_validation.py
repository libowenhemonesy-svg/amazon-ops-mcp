from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from amazon_ops_mcp.errors import ErrorCode, SafeServiceError
from amazon_ops_mcp.models import AdvertisingQuery


def query(**overrides):
    values = {"marketplace": "US", "start_date": date.today() - timedelta(days=30), "end_date": date.today(), "sort_field": "spend", "sort_type": "desc"}
    values.update(overrides)
    return values


def test_31_day_range_is_allowed():
    assert AdvertisingQuery.model_validate(query()).limit == 10


def test_32_day_range_is_rejected():
    with pytest.raises(SafeServiceError, match=ErrorCode.DATE_RANGE_EXCEEDED):
        AdvertisingQuery.model_validate(query(start_date=date.today() - timedelta(days=31)))


def test_reversed_dates_are_rejected():
    with pytest.raises(SafeServiceError, match=ErrorCode.INVALID_REQUEST):
        AdvertisingQuery.model_validate(query(start_date=date.today(), end_date=date.today() - timedelta(days=1)))


def test_future_date_is_rejected():
    with pytest.raises(SafeServiceError, match=ErrorCode.FUTURE_DATE_NOT_ALLOWED):
        AdvertisingQuery.model_validate(query(end_date=date.today() + timedelta(days=1)))


@pytest.mark.parametrize("field,value", [("marketplace", "JP"), ("limit", 101), ("sort_field", "impressions")])
def test_invalid_enums_and_limits_are_rejected(field, value):
    with pytest.raises(ValidationError):
        AdvertisingQuery.model_validate(query(**{field: value}))
