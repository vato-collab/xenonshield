from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models.event import Event
from ..schemas.event import EventIn, EventOut
from ..schemas.alert import AlertOut
from ..services.pipeline import pipeline
from ..services.stream import alert_stream
from ..api.metrics import EVENT_COUNTER
from ..core.config import settings
from ..services.async_worker import async_worker
from ..services.integrations import cache_event
from ..services.graph_stream import graph_stream
from ..core.security import require_role
from ..core.deps import tenant_rate_limit, tenant_rate_limit_from_event, tenant_rate_limit_from_batch

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", response_model=EventOut)
async def ingest_event(
    payload: EventIn,
    db: Session = Depends(get_db),
    _user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit_from_event),
):
    event = Event(**payload.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    EVENT_COUNTER.labels(tenant_id=event.tenant_id).inc()
    cache_event({"event_id": event.event_id, "tenant_id": event.tenant_id, "amount": event.amount})

    if settings.async_pipeline_enabled:
        await async_worker.enqueue(event)
    else:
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
    await graph_stream.broadcast(
        {
            "type": "graph_update",
            "tenant_id": event.tenant_id,
            "event_id": event.event_id,
        }
    )

    return event


@router.post("/batch", response_model=List[EventOut])
async def ingest_batch(
    payload: List[EventIn],
    db: Session = Depends(get_db),
    _user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit_from_batch),
):
    events: List[Event] = []
    for item in payload:
        event = Event(**item.model_dump())
        db.add(event)
        events.append(event)
    db.commit()

    for event in events:
        db.refresh(event)
        EVENT_COUNTER.labels(tenant_id=event.tenant_id).inc()
        cache_event({"event_id": event.event_id, "tenant_id": event.tenant_id, "amount": event.amount})
        if settings.async_pipeline_enabled:
            await async_worker.enqueue(event)
        else:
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
        await graph_stream.broadcast(
            {
                "type": "graph_update",
                "tenant_id": event.tenant_id,
                "event_id": event.event_id,
            }
        )

    return events


@router.get("", response_model=List[EventOut])
def list_events(
    tenant_id: str,
    db: Session = Depends(get_db),
    _user=Depends(require_role("viewer")),
    _rate=Depends(tenant_rate_limit),
):
    return (
        db.query(Event)
        .filter(Event.tenant_id == tenant_id)
        .order_by(Event.created_at.desc())
        .limit(200)
        .all()
    )


@router.get("/{event_id}", response_model=EventOut)
def get_event(
    event_id: str,
    tenant_id: str,
    db: Session = Depends(get_db),
    _user=Depends(require_role("viewer")),
    _rate=Depends(tenant_rate_limit),
):
    event = db.query(Event).filter(Event.tenant_id == tenant_id, Event.event_id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event
