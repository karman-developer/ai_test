import os
from datetime import datetime, timezone
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import MaintenanceNotice, NoticeStatus
from .schemas import AdminNotice, NoticeSync, PublicNotice, SyncResult

Base.metadata.create_all(bind=engine)
app = FastAPI(title="製品メンテナンス・不具合情報", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(","),
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type", "X-API-Key"],
)
security = HTTPBearer(auto_error=False)
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "local-admin-token")
SYSTEM_API_KEY = os.getenv("SYSTEM_API_KEY", "local-system-api-key")


def require_admin(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)]):
    if credentials is None or credentials.credentials != ADMIN_TOKEN:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="管理者認証が必要です")


def require_system_key(x_api_key: Annotated[str | None, Header()] = None):
    if x_api_key != SYSTEM_API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="APIキーが無効です")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/public/notices", response_model=list[PublicNotice])
def public_notices(db: Annotated[Session, Depends(get_db)]):
    return db.scalars(
        select(MaintenanceNotice)
        .where(MaintenanceNotice.status == NoticeStatus.approved)
        .order_by(MaintenanceNotice.published_at.desc().nullslast(), MaintenanceNotice.id.desc())
    ).all()


@app.get("/api/admin/notices", response_model=list[AdminNotice], dependencies=[Depends(require_admin)])
def admin_notices(
    db: Annotated[Session, Depends(get_db)],
    notice_status: Annotated[str | None, Query(alias="status")] = None,
):
    query = select(MaintenanceNotice).order_by(MaintenanceNotice.created_at.desc(), MaintenanceNotice.id.desc())
    if notice_status and notice_status != "all":
        try:
            parsed = NoticeStatus(notice_status)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail="status は pending / approved / rejected を指定してください") from exc
        query = query.where(MaintenanceNotice.status == parsed)
    return db.scalars(query).all()


def review_notice(notice_id: int, target: NoticeStatus, db: Session):
    notice = db.get(MaintenanceNotice, notice_id)
    if notice is None:
        raise HTTPException(status_code=404, detail="お知らせが見つかりません")
    notice.status = target
    notice.reviewed_by = "品質保証部 管理者"
    if target == NoticeStatus.approved:
        notice.published_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(notice)
    return notice


@app.post("/api/admin/notices/{notice_id}/approve", response_model=AdminNotice, dependencies=[Depends(require_admin)])
def approve_notice(notice_id: int, db: Annotated[Session, Depends(get_db)]):
    return review_notice(notice_id, NoticeStatus.approved, db)


@app.post("/api/admin/notices/{notice_id}/reject", response_model=AdminNotice, dependencies=[Depends(require_admin)])
def reject_notice(notice_id: int, db: Annotated[Session, Depends(get_db)]):
    return review_notice(notice_id, NoticeStatus.rejected, db)


@app.post("/api/system/sync", response_model=SyncResult, dependencies=[Depends(require_system_key)])
def sync_notices(records: list[NoticeSync], db: Annotated[Session, Depends(get_db)]):
    inserted = updated = protected = 0
    for record in records:
        data = record.model_dump()
        notice = db.scalar(select(MaintenanceNotice).where(MaintenanceNotice.external_id == record.external_id))
        if notice is None:
            db.add(MaintenanceNotice(**data, status=NoticeStatus.pending))
            inserted += 1
        elif notice.status == NoticeStatus.pending:
            for key, value in data.items():
                setattr(notice, key, value)
            updated += 1
        else:
            protected += 1
    db.commit()
    return SyncResult(inserted=inserted, updated=updated, protected=protected)
