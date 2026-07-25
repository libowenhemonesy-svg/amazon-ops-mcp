from __future__ import annotations

from datetime import date
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .errors import ErrorCode, SafeServiceError


class Marketplace(StrEnum):
    US = "US"
    CA = "CA"
    UK = "UK"
    DE = "DE"
    FR = "FR"
    IT = "IT"
    ES = "ES"


class SortField(StrEnum):
    SPEND = "spend"
    SALES = "sales"
    ACOS = "acos"
    CLICKS = "clicks"
    ORDERS = "orders"


class SortType(StrEnum):
    ASC = "asc"
    DESC = "desc"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AdvertisingQuery(StrictModel):
    marketplace: Marketplace
    start_date: date
    end_date: date
    limit: Annotated[int, Field(default=10, ge=1, le=100)] = 10
    page: Annotated[int, Field(default=1, ge=1)] = 1
    sort_field: SortField
    sort_type: SortType

    @model_validator(mode="after")
    def validate_dates(self) -> "AdvertisingQuery":
        if self.start_date > self.end_date:
            raise SafeServiceError(ErrorCode.INVALID_REQUEST)
        if self.end_date > date.today():
            raise SafeServiceError(ErrorCode.FUTURE_DATE_NOT_ALLOWED)
        if (self.end_date - self.start_date).days + 1 > 31:
            raise SafeServiceError(ErrorCode.DATE_RANGE_EXCEEDED)
        return self


class SafeAdRecord(StrictModel):
    product_code: str = Field(pattern=r"^P_[A-F0-9]{8}$")
    marketplace: Marketplace
    report_date: date
    ad_spend: float = Field(ge=0)
    ad_sales: float = Field(ge=0)
    acos: float | None = None
    ctr: float | None = None
    conversion_rate: float | None = None
    inventory_status: Literal["critical", "low", "normal", "healthy", "unknown"]
    available_days: float | None = None
    profit_index: int | None = None
    profit_trend: Literal["improving", "stable", "declining"] | None = None


class SafeResponse(StrictModel):
    request_id: str = Field(pattern=r"^REQ-[A-Za-z0-9_-]{1,128}$")
    status: Literal["success"]
    data: list[SafeAdRecord] = Field(max_length=100)


class SafeAdCampaignRecord(SafeAdRecord):
    """Whitelisted campaign-report record."""


class SafeAdKeywordRecord(SafeAdRecord):
    """Whitelisted keyword-report record."""


class SafeAdTargetingRecord(SafeAdRecord):
    """Whitelisted targeting-report record."""


class SafeAdCampaignResponse(SafeResponse):
    data: list[SafeAdCampaignRecord] = Field(max_length=100)


class SafeAdKeywordResponse(SafeResponse):
    data: list[SafeAdKeywordRecord] = Field(max_length=100)


class SafeAdTargetingResponse(SafeResponse):
    data: list[SafeAdTargetingRecord] = Field(max_length=100)
