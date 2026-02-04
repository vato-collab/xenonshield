from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db.session import get_db
from ..core.security import require_role
from ..core.deps import tenant_rate_limit
from ..services.graph import build_graph

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("")
def graph(tenant_id: str, db: Session = Depends(get_db), _user=Depends(require_role("viewer")), _rate=Depends(tenant_rate_limit)):
    return build_graph(db, tenant_id)
