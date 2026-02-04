from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class AlertOut(BaseModel):
    id: int
    tenant_id: str
    event_id: str
    risk_score: float
    severity: str
    reasons: List[str]
    model_scores: Optional[Dict[str, Any]]
    status: str
    assignee: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
