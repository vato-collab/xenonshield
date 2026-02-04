from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models.audit import AuditLog
from ..schemas.audit import AuditOut
from ..core.security import require_role

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("", response_model=List[AuditOut])
def list_audit(db: Session = Depends(get_db), _user=Depends(require_role("admin")), limit: int = 200):
    return db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
