from typing import Any, Dict

from sqlalchemy.orm import Session

from ..db.session import SessionLocal
from ..models.event import Event
from ..schemas.event import EventIn
from .pipeline import pipeline
from .stream import alert_stream


async def handle_kafka_event(message: Dict[str, Any]) -> None:
    payload = EventIn(**message)
    db: Session = SessionLocal()
    try:
        event = Event(**payload.model_dump())
        db.add(event)
        db.commit()
        db.refresh(event)
        alert = await pipeline.process_event(db, event)
        if alert:
            await alert_stream.broadcast(
                {
                    "type": "alert",
                    "alert_id": alert.id,
                    "tenant_id": alert.tenant_id,
                    "risk_score": alert.risk_score,
                    "severity": alert.severity,
                    "reasons": alert.reasons,
                }
            )
    finally:
        db.close()
