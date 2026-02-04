from typing import List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models.event import Event
from ..services.demo_generator import generate_events, generate_attack_burst
from ..services.pipeline import pipeline
from ..services.stream import alert_stream
from ..core.security import require_role
from ..core.deps import tenant_rate_limit
from ..core.config import settings
from ..services.async_worker import async_worker
from ..services.graph_stream import graph_stream

router = APIRouter(prefix="/demo", tags=["demo"])


@router.post("/seed")
async def seed_demo(
    tenant_id: str,
    count: int = 200,
    fraud_intensity: float = 0.2,
    seed: Optional[int] = None,
    db: Session = Depends(get_db),
    _user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit),
):
    if not settings.demo_mode:
        return {"error": "Demo mode disabled"}
    events = generate_events(tenant_id, count, fraud_intensity, seed)
    alerts = 0
    enqueued = 0
    for payload in events:
        event = Event(**payload)
        db.add(event)
        db.commit()
        db.refresh(event)
        if settings.async_pipeline_enabled:
            await async_worker.enqueue(event)
            enqueued += 1
        else:
            alert = await pipeline.process_event(db, event)
            if alert:
                alerts += 1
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
        await graph_stream.broadcast({"type": "graph_update", "tenant_id": event.tenant_id, "event_id": event.event_id})

    return {"seeded": len(events), "alerts": alerts, "enqueued": enqueued}


@router.post("/attack")
async def run_attack(
    tenant_id: str,
    intensity: int = 20,
    db: Session = Depends(get_db),
    _user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit),
):
    if not settings.demo_mode:
        return {"error": "Demo mode disabled"}
    events = generate_attack_burst(tenant_id, intensity)
    alerts = 0
    enqueued = 0
    for payload in events:
        event = Event(**payload)
        db.add(event)
        db.commit()
        db.refresh(event)
        if settings.async_pipeline_enabled:
            await async_worker.enqueue(event)
            enqueued += 1
        else:
            alert = await pipeline.process_event(db, event)
            if alert:
                alerts += 1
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
        await graph_stream.broadcast({"type": "graph_update", "tenant_id": event.tenant_id, "event_id": event.event_id})

    return {"attack_events": len(events), "alerts": alerts, "enqueued": enqueued}
