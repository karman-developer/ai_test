from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import DateTime, Enum as SqlEnum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class NoticeStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class MaintenanceNotice(Base):
    __tablename__ = "maintenance_notices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    external_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    product_name: Mapped[str] = mapped_column(String(200))
    model_number: Mapped[str] = mapped_column(String(100))
    public_description: Mapped[str] = mapped_column(Text)
    internal_cause_memo: Mapped[str | None] = mapped_column(Text, nullable=True)
    estimated_cost: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[NoticeStatus] = mapped_column(SqlEnum(NoticeStatus), default=NoticeStatus.pending, index=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
