from typing import Dict, Optional

from sqlalchemy.orm import Session

from ..core.config import settings
from ..models.alert import Alert
from ..models.event import Event
from .rule_engine import RuleEngine
from .anomaly_models import get_registry
from .scoring import combine_scores
from ..api.metrics import ALERT_COUNTER
from .integrations import publish_kafka, send_siem, export_snowflake, cache_alert
from .triage_stream import triage_stream
from .triage_rules import auto_assign


class Pipeline:
    def __init__(self) -> None:
        self.rule_engine = RuleEngine()
        self.registry = get_registry(
            settings.model_window_size,
            settings.model_min_train_samples,
            settings.model_refit_interval,
        )

    async def process_event(self, db: Session, event: Event) -> Optional[Alert]:
        rule_results = self.rule_engine.evaluate(db, event)
        model_scores = self.registry.update_and_score(
            event.tenant_id,
            {
                "amount": event.amount,
                "occurred_at": event.occurred_at,
                "country": event.country,
                "device_id": event.device_id,
                "merchant_id": event.merchant_id,
                "account_id": event.account_id,
            },
        )

        risk_score, reasons, severity = combine_scores(rule_results, model_scores)

        if risk_score < 35:
            return None

        alert = Alert(
            tenant_id=event.tenant_id,
            event_id=event.event_id,
            risk_score=risk_score,
            severity=severity,
            reasons=reasons,
            model_scores=model_scores,
            status="open",
        )
        auto_assign(alert)
        db.add(alert)
        db.commit()
        db.refresh(alert)
        ALERT_COUNTER.labels(tenant_id=alert.tenant_id, severity=alert.severity).inc()
        await publish_kafka({"alert_id": alert.id, "tenant_id": alert.tenant_id, "risk": alert.risk_score})
        cache_alert({"alert_id": alert.id, "tenant_id": alert.tenant_id, "severity": alert.severity})
        send_siem({"alert_id": alert.id, "tenant_id": alert.tenant_id, "severity": alert.severity})
        export_snowflake({"alert_id": alert.id, "tenant_id": alert.tenant_id})
        await triage_stream.broadcast(
            {
                "type": "triage_update",
                "tenant_id": alert.tenant_id,
                "alert_id": alert.id,
                "severity": alert.severity,
            }
        )
        return alert


pipeline = Pipeline()
