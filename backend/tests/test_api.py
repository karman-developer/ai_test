import os

os.environ["DATABASE_URL"] = "sqlite:///./test-maintenance.db"

from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import MaintenanceNotice, NoticeStatus


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        db.add_all([
            MaintenanceNotice(external_id="T-1", product_name="Product A", model_number="A-1", public_description="公開案内", internal_cause_memo="機密原因", estimated_cost=12345, status=NoticeStatus.pending),
            MaintenanceNotice(external_id="T-2", product_name="Product B", model_number="B-2", public_description="公開済み案内", internal_cause_memo="社内メモ", estimated_cost=67890, status=NoticeStatus.approved),
        ])
        db.commit()


client = TestClient(app)
ADMIN = {"Authorization": "Bearer local-admin-token"}


def test_public_response_contains_only_approved_and_no_internal_fields():
    response = client.get("/api/public/notices")
    assert response.status_code == 200
    assert [item["product_name"] for item in response.json()] == ["Product B"]
    assert "internal_cause_memo" not in response.text
    assert "estimated_cost" not in response.text
    assert "社内メモ" not in response.text


def test_admin_api_requires_auth_and_can_filter():
    assert client.get("/api/admin/notices").status_code == 401
    response = client.get("/api/admin/notices?status=pending", headers=ADMIN)
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["estimated_cost"] == 12345


def test_approve_publishes_and_reject_hides():
    approved = client.post("/api/admin/notices/1/approve", headers=ADMIN)
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"
    assert approved.json()["published_at"]
    rejected = client.post("/api/admin/notices/2/reject", headers=ADMIN)
    assert rejected.status_code == 200
    assert rejected.json()["status"] == "rejected"
    assert [item["product_name"] for item in client.get("/api/public/notices").json()] == ["Product A"]


def test_sync_auth_and_protects_approved_records():
    payload = [
        {"external_id": "T-1", "product_name": "Updated A", "model_number": "A-1", "public_description": "新案内"},
        {"external_id": "T-2", "product_name": "Tampered B", "model_number": "B-2", "public_description": "改ざん"},
        {"external_id": "T-3", "product_name": "Product C", "model_number": "C-3", "public_description": "案内"},
    ]
    assert client.post("/api/system/sync", json=payload).status_code == 401
    response = client.post("/api/system/sync", json=payload, headers={"X-API-Key": "local-system-api-key"})
    assert response.status_code == 200
    assert response.json() == {"inserted": 1, "updated": 1, "protected": 1}
    records = {r["external_id"]: r for r in client.get("/api/admin/notices", headers=ADMIN).json()}
    assert records["T-1"]["product_name"] == "Updated A"
    assert records["T-2"]["product_name"] == "Product B"
    assert records["T-3"]["status"] == "pending"
