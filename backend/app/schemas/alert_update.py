from typing import Optional

from pydantic import BaseModel


class AlertUpdate(BaseModel):
    status: Optional[str] = None
    assignee: Optional[str] = None
