import csv
import io
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models.case import Case
from ..schemas.case import CaseCreate, CaseOut, CaseUpdate, CaseAddNote
from ..core.security import require_role
from ..core.deps import tenant_rate_limit, tenant_rate_limit_from_case
from ..services.audit import log_audit
from ..api.metrics import CASE_COUNTER
from ..services.llm_summary import summarize_case

router = APIRouter(prefix="/cases", tags=["cases"])


@router.post("", response_model=CaseOut)
def create_case(
    payload: CaseCreate,
    db: Session = Depends(get_db),
    user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit_from_case),
):
    case = Case(
        tenant_id=payload.tenant_id,
        alert_id=payload.alert_id,
        assignee=payload.assignee,
        status="open",
        notes=[],
    )
    db.add(case)
    db.commit()
    db.refresh(case)
    CASE_COUNTER.labels(tenant_id=case.tenant_id).inc()
    log_audit(db, actor=user.username, action="case_created", target=str(case.id))
    return case


@router.get("", response_model=List[CaseOut])
def list_cases(
    tenant_id: str,
    db: Session = Depends(get_db),
    _user=Depends(require_role("viewer")),
    _rate=Depends(tenant_rate_limit),
):
    return (
        db.query(Case)
        .filter(Case.tenant_id == tenant_id)
        .order_by(Case.created_at.desc())
        .limit(200)
        .all()
    )


@router.patch("/{case_id}", response_model=CaseOut)
def update_case(
    case_id: int,
    payload: CaseUpdate,
    tenant_id: str,
    db: Session = Depends(get_db),
    user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit),
):
    case = db.query(Case).filter(Case.id == case_id, Case.tenant_id == tenant_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if payload.status:
        case.status = payload.status
    if payload.assignee is not None:
        case.assignee = payload.assignee

    db.commit()
    db.refresh(case)
    log_audit(db, actor=user.username, action="case_updated", target=str(case.id))
    return case


@router.post("/{case_id}/notes", response_model=CaseOut)
def add_note(
    case_id: int,
    payload: CaseAddNote,
    tenant_id: str,
    db: Session = Depends(get_db),
    user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit),
):
    case = db.query(Case).filter(Case.id == case_id, Case.tenant_id == tenant_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    note = {
        "author": payload.author,
        "note": payload.note,
        "timestamp": datetime.utcnow().isoformat(),
    }
    notes = case.notes or []
    notes.append(note)
    case.notes = notes
    db.commit()
    db.refresh(case)
    log_audit(db, actor=user.username, action="case_note_added", target=str(case.id))
    return case


@router.get("/export/csv")
def export_cases(
    tenant_id: str,
    db: Session = Depends(get_db),
    user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit),
):
    cases = db.query(Case).filter(Case.tenant_id == tenant_id).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "tenant_id", "alert_id", "status", "assignee", "created_at"])
    for case in cases:
        writer.writerow([case.id, case.tenant_id, case.alert_id, case.status, case.assignee, case.created_at])

    output.seek(0)
    log_audit(db, actor=user.username, action="case_export", target=tenant_id)
    return StreamingResponse(output, media_type="text/csv")


@router.get("/{case_id}/summary")
def case_summary(
    case_id: int,
    tenant_id: str,
    db: Session = Depends(get_db),
    _user=Depends(require_role("analyst")),
    _rate=Depends(tenant_rate_limit),
):
    case = db.query(Case).filter(Case.id == case_id, Case.tenant_id == tenant_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    summary = summarize_case({"case_id": case.id, "alert_id": case.alert_id, "tenant_id": case.tenant_id})
    return {"case_id": case.id, "summary": summary}
