from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class CaseCreate(BaseModel):
    tenant_id: str
    alert_id: int
    assignee: Optional[str] = None


class CaseNote(BaseModel):
    author: str
    note: str
    timestamp: datetime


class CaseUpdate(BaseModel):
    status: Optional[str] = None
    assignee: Optional[str] = None


class CaseAddNote(BaseModel):
    author: str
    note: str


class CaseOut(BaseModel):
    id: int
    tenant_id: str
    alert_id: int
    status: str
    assignee: Optional[str]
    notes: List[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True
