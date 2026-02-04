from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models.alert import Alert
from ..schemas.alert import AlertOut
from ..schemas.alert_update import AlertUpdate
from ..services.triage_stream import triage_stream
from ..core.security import require_role
from ..core.deps import tenant_rate_limit

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=List[AlertOut])
def list_alerts(
    tenant_id: str,
    db: Session = Depends(get_db),
    _user=Depends(require_role("viewer")),
    _rate=Depends(tenant_rate_limit),
):
    return (
        db.query(Alert)
        .filter(Alert.tenant_id == tenant_id)
        .order_by(Alert.created_at.desc())
        .limit(200)
        .all()
    )


@router.get("/{alert_id}", response_model=AlertOut)
def get_alert(
    alert_id: int,
    tenant_id: str,
    db: Session = Depends(get_db),
    _user=Depends(require_role("viewer")),
    _rate=Depends(tenant_rate_limit),
):
    alert = db.query(Alert).filter(Alert.id == alert_id, Alert.tenant_id == tenant_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.patch("/{alert_id}", response_model=AlertOut)
def update_alert(
    alert_id: int,
    tenant_id: str,
    payload: AlertUpdate,
    db: Session = Depends(get_db),
    _user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit),
):
    alert = db.query(Alert).filter(Alert.id == alert_id, Alert.tenant_id == tenant_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    if payload.status:
        alert.status = payload.status
    if payload.assignee is not None:
        alert.assignee = payload.assignee
    db.commit()
    db.refresh(alert)
    try:
        import asyncio
        asyncio.create_task(
            triage_stream.broadcast(
                {"type": "triage_update", "tenant_id": alert.tenant_id, "alert_id": alert.id}
            )
        )
    except Exception:
        pass
    return alert
