from fastapi import APIRouter
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST, Counter
from starlette.responses import Response

router = APIRouter(tags=["metrics"])

REQUEST_COUNTER = Counter("xenonshield_requests_total", "Total API requests", ["path", "method"])
EVENT_COUNTER = Counter("xenonshield_events_total", "Total events ingested", ["tenant_id"])
ALERT_COUNTER = Counter("xenonshield_alerts_total", "Total alerts created", ["tenant_id", "severity"])
CASE_COUNTER = Counter("xenonshield_cases_total", "Total cases created", ["tenant_id"])
AUTH_COUNTER = Counter("xenonshield_auth_total", "Total auth events", ["action"])


@router.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
