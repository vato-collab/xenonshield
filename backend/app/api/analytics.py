from collections import Counter
from typing import Dict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models.alert import Alert
from ..core.security import require_role
from ..core.deps import tenant_rate_limit

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/calibration")
def calibration(tenant_id: str, db: Session = Depends(get_db), _user=Depends(require_role("analyst")), _rate=Depends(tenant_rate_limit)):
    alerts = db.query(Alert).filter(Alert.tenant_id == tenant_id).all()

    if not alerts:
        return {"hist": [], "severities": {}, "avg_risk": 0.0, "count": 0}

    buckets = [0] * 10
    severities = Counter()
    total = 0.0

    for alert in alerts:
        total += alert.risk_score
        idx = min(9, int(alert.risk_score // 10))
        buckets[idx] += 1
        severities[alert.severity] += 1

    hist = [{"bucket": f"{i*10}-{i*10+9}", "count": buckets[i]} for i in range(10)]
    return {
        "hist": hist,
        "severities": dict(severities),
        "avg_risk": round(total / max(len(alerts), 1), 2),
        "count": len(alerts),
    }
