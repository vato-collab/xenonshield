from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..models.tenant import Tenant
from ..schemas.tenant import TenantOut
from ..core.security import require_role

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.get("", response_model=List[TenantOut])
def list_tenants(db: Session = Depends(get_db), _user=Depends(require_role("viewer"))):
    return db.query(Tenant).order_by(Tenant.name.asc()).all()
