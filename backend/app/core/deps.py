from typing import List

from fastapi import Request

from ..schemas.event import EventIn
from ..schemas.case import CaseCreate

from .rate_limit import tenant_rate_limiter


def enforce_tenant_rate_limit(tenant_id: str, request: Request):
    tenant_rate_limiter.check(request, tenant_id)


def tenant_rate_limit(tenant_id: str, request: Request):
    enforce_tenant_rate_limit(tenant_id, request)


def tenant_rate_limit_from_event(payload: EventIn, request: Request):
    enforce_tenant_rate_limit(payload.tenant_id, request)


def tenant_rate_limit_from_batch(payload: List[EventIn], request: Request):
    if not payload:
        return
    enforce_tenant_rate_limit(payload[0].tenant_id, request)


def tenant_rate_limit_from_case(payload: CaseCreate, request: Request):
    enforce_tenant_rate_limit(payload.tenant_id, request)
