from datetime import datetime

from pydantic import BaseModel, ConfigDict

from .models import NoticeStatus


class NoticeSync(BaseModel):
    external_id: str
    product_name: str
    model_number: str
    public_description: str
    internal_cause_memo: str | None = None
    estimated_cost: int | None = None


class PublicNotice(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_name: str
    model_number: str
    public_description: str
    published_at: datetime | None


class AdminNotice(PublicNotice):
    external_id: str
    internal_cause_memo: str | None
    estimated_cost: int | None
    status: NoticeStatus
    reviewed_by: str | None
    created_at: datetime


class SyncResult(BaseModel):
    inserted: int
    updated: int
    protected: int
