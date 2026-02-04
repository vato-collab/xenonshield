from typing import Optional, Dict

from sqlalchemy.orm import Session

from ..models.audit import AuditLog


def log_audit(db: Session, actor: str, action: str, target: Optional[str] = None, metadata: Optional[Dict] = None) -> None:
    entry = AuditLog(actor=actor, action=action, target=target, meta=metadata or {})
    db.add(entry)
    db.commit()
