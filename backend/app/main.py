import asyncio

from fastapi import FastAPI, Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .core.config import settings
from .core.logging import configure_logging
from .core.rate_limit import rate_limiter
from .db.session import engine, SessionLocal
from .db.base import Base
from .models.user import User
from .models.tenant import Tenant
from .core.security import hash_password
from .api import auth, events, alerts, cases, tenants, demo, metrics, health, audit, graph, triage, analytics
from .services.stream import alert_stream
from .services.graph_stream import graph_stream
from .services.triage_stream import triage_stream
from .api.metrics import REQUEST_COUNTER
from .services.async_worker import async_worker
from .services.integrations import init_kafka, close_kafka, init_redis, close_redis, consume_kafka
from .services.kafka_ingest import handle_kafka_event

if settings.otel_enabled:
    from opentelemetry import trace
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

configure_logging()

app = FastAPI(title=settings.app_name)

if settings.otel_enabled:
    try:
        resource = Resource.create({"service.name": settings.otel_service_name})
        provider = TracerProvider(resource=resource)
        processor = BatchSpanProcessor(OTLPSpanExporter(endpoint=settings.otel_exporter_otlp_endpoint))
        provider.add_span_processor(processor)
        trace.set_tracer_provider(provider)
        FastAPIInstrumentor.instrument_app(app)
    except Exception:
        pass

allowed_origins = [origin.strip() for origin in settings.allowed_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins or ["http://localhost:3000"],
    allow_credentials=settings.allow_credentials,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    rate_limiter.check(request)
    response = await call_next(request)
    REQUEST_COUNTER.labels(path=request.url.path, method=request.method).inc()
    return response


app.include_router(health.router)
app.include_router(metrics.router)
app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(events.router, prefix=settings.api_v1_prefix)
app.include_router(alerts.router, prefix=settings.api_v1_prefix)
app.include_router(cases.router, prefix=settings.api_v1_prefix)
app.include_router(tenants.router, prefix=settings.api_v1_prefix)
app.include_router(demo.router, prefix=settings.api_v1_prefix)
app.include_router(audit.router, prefix=settings.api_v1_prefix)
app.include_router(graph.router, prefix=settings.api_v1_prefix)
app.include_router(triage.router, prefix=settings.api_v1_prefix)
app.include_router(analytics.router, prefix=settings.api_v1_prefix)


@app.on_event("startup")
def startup():
    if settings.demo_mode:
        Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        if settings.demo_mode and db.query(User).count() == 0:
            db.add_all(
                [
                    User(username="admin", hashed_password=hash_password("admin123"), role="admin"),
                    User(username="analyst", hashed_password=hash_password("analyst123"), role="analyst"),
                    User(username="viewer", hashed_password=hash_password("viewer123"), role="viewer"),
                ]
            )

        if settings.demo_mode and db.query(Tenant).count() == 0:
            db.add_all(
                [
                    Tenant(tenant_id="orion-bank", name="Orion Bank"),
                    Tenant(tenant_id="helix-pay", name="Helix Pay"),
                    Tenant(tenant_id="nova-retail", name="Nova Retail"),
                ]
            )

        db.commit()
    finally:
        db.close()

    init_redis()
    if settings.kafka_enabled:
        asyncio.create_task(init_kafka())

    if settings.async_pipeline_enabled:
        asyncio.create_task(async_worker.start())

    if settings.kafka_consumer_enabled:
        asyncio.create_task(consume_kafka(handle_kafka_event))


@app.on_event("shutdown")
async def shutdown():
    await close_kafka()
    close_redis()


@app.websocket("/ws/alerts")
async def alerts_ws(websocket: WebSocket):
    await alert_stream.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except Exception:  # noqa: BLE001
        alert_stream.disconnect(websocket)


@app.websocket("/ws/graph")
async def graph_ws(websocket: WebSocket):
    await graph_stream.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except Exception:  # noqa: BLE001
        graph_stream.disconnect(websocket)


@app.websocket("/ws/triage")
async def triage_ws(websocket: WebSocket):
    await triage_stream.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except Exception:  # noqa: BLE001
        triage_stream.disconnect(websocket)
