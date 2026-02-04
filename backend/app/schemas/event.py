from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class EventIn(BaseModel):
    tenant_id: str
    event_id: str
    account_id: str
    amount: float = Field(gt=0)
    currency: str = "USD"
    device_id: Optional[str] = None
    ip_address: Optional[str] = None
    country: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    merchant_id: Optional[str] = None
    occurred_at: datetime
    payload: Optional[Dict[str, Any]] = None


class EventOut(EventIn):
    id: int

    class Config:
        from_attributes = True
