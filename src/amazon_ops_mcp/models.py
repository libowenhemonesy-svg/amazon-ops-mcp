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


class SafeResponse(StrictModel):
    request_id: str = Field(pattern=r"^REQ-[A-Za-z0-9_-]{1,128}$")
    status: Literal["success"]


class SafeAdBaseRecord(StrictModel):
    """Shared safe advertising fields; n8n performs all name-to-code conversion."""

    marketplace: Marketplace
    report_date: date
    ad_spend: float = Field(ge=0)
    ad_sales: float = Field(ge=0)
    owner_code: str | None = Field(default=None, pattern=r"^OWNER_[A-Z0-9]{8,32}$")
    shop_code: str | None = Field(default=None, pattern=r"^SHOP_[A-Z0-9]{8,32}$")
    supplier_code: str | None = Field(default=None, pattern=r"^SUPPLIER_[A-Z0-9]{8,32}$")


class SafeAdCampaignRecord(SafeAdBaseRecord):
    """Draft campaign contract; real field mapping awaits company n8n review."""

    campaign_name: str = Field(min_length=1, max_length=256)
    acos: float | None = None


class SafeAdKeywordRecord(SafeAdBaseRecord):
    """Draft keyword contract; real field mapping awaits company n8n review."""

    keyword: str = Field(min_length=1, max_length=256)
    campaign_name: str | None = Field(default=None, min_length=1, max_length=256)
    clicks: int = Field(ge=0)


class SafeAdTargetingRecord(SafeAdBaseRecord):
    """Draft targeting contract; real field mapping awaits company n8n review."""

    targeting: str = Field(min_length=1, max_length=256)
    campaign_name: str | None = Field(default=None, min_length=1, max_length=256)
    orders: int = Field(ge=0)


class SafeAdCampaignResponse(SafeResponse):
    data: list[SafeAdCampaignRecord] = Field(max_length=100)


class SafeAdKeywordResponse(SafeResponse):
    data: list[SafeAdKeywordRecord] = Field(max_length=100)


class SafeAdTargetingResponse(SafeResponse):
    data: list[SafeAdTargetingRecord] = Field(max_length=100)
