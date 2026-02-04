from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models.alert import Alert
from ..schemas.alert import AlertOut
from ..core.security import require_role
from ..core.deps import tenant_rate_limit
from ..services.triage_rules import auto_assign

router = APIRouter(prefix="/triage", tags=["triage"])


@router.get("", response_model=List[AlertOut])
def triage_queue(
    tenant_id: str,
    db: Session = Depends(get_db),
    _user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit),
):
    return (
        db.query(Alert)
        .filter(Alert.tenant_id == tenant_id, Alert.status == "open")
        .order_by(Alert.risk_score.desc())
        .limit(200)
        .all()
    )


@router.post("/auto-assign")
def auto_assign_queue(
    tenant_id: str,
    db: Session = Depends(get_db),
    _user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit),
):
    alerts = db.query(Alert).filter(Alert.tenant_id == tenant_id, Alert.status == "open").all()
    updated = 0
    for alert in alerts:
        if auto_assign(alert):
            updated += 1
    db.commit()
    return {"updated": updated}
