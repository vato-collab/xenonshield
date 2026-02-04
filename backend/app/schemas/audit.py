from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel


class AuditOut(BaseModel):
    id: int
    actor: str
    action: str
    target: Optional[str]
    meta: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True
