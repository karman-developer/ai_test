"""Insert five local demo notices (3 pending, 2 approved). Safe to rerun."""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import MaintenanceNotice, NoticeStatus

Base.metadata.create_all(bind=engine)
now = datetime.now(timezone.utc)
notices = [
    ("DEMO-001", "Aster 空気清浄機", "AS-400", "フィルター部品の交換をお願いしております。対象のお客様には順次ご案内いたします。", "接着工程の温度逸脱を確認。対象ロットを調査中。", 280000, NoticeStatus.pending),
    ("DEMO-002", "Aster 空気清浄機", "AS-220", "一部製品で電源が入らない場合があります。点検方法をご確認ください。", "電源基板のコネクタ嵌合を検証中。", 150000, NoticeStatus.pending),
    ("DEMO-003", "Mizu 浄水器", "MZ-10", "定期メンテナンスに伴い、交換カートリッジの発送に遅れが生じています。", "物流拠点の在庫配置を確認。", 90000, NoticeStatus.pending),
    ("DEMO-004", "Hoshi LED デスクライト", "HL-7", "スイッチの動作が不安定になる場合があります。無償点検を受け付けています。", "スイッチ接点材の摩耗が想定より早い。", 410000, NoticeStatus.approved),
    ("DEMO-005", "Kaze サーキュレーター", "KC-18", "特定の製造番号の製品で異音が発生する場合があります。点検をご案内します。", "ファン固定ねじの締結条件を調査済み。", 220000, NoticeStatus.approved),
]
with SessionLocal() as db:
    for offset, (external_id, product_name, model_number, public_description, memo, cost, notice_status) in enumerate(notices):
        existing = db.scalar(select(MaintenanceNotice).where(MaintenanceNotice.external_id == external_id))
        if existing is None:
            db.add(MaintenanceNotice(
                external_id=external_id,
                product_name=product_name,
                model_number=model_number,
                public_description=public_description,
                internal_cause_memo=memo,
                estimated_cost=cost,
                status=notice_status,
                reviewed_by="品質保証部 管理者" if notice_status == NoticeStatus.approved else None,
                published_at=now - timedelta(days=offset) if notice_status == NoticeStatus.approved else None,
                created_at=now - timedelta(hours=offset),
            ))
    db.commit()
print("デモデータを確認しました（pending 3件、approved 2件）。")
