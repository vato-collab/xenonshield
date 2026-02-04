from datetime import datetime, timedelta
from typing import List, Tuple

from sqlalchemy.orm import Session

from ..models.event import Event
from ..utils.geo import haversine_km


VELOCITY_WINDOW_MINUTES = 5
VELOCITY_THRESHOLD = 5
AMOUNT_THRESHOLD = 5000
IMPOSSIBLE_TRAVEL_KMH = 900


class RuleResult:
    def __init__(self, name: str, score: float, reason: str) -> None:
        self.name = name
        self.score = score
        self.reason = reason


class RuleEngine:
    def evaluate(self, db: Session, event: Event) -> List[RuleResult]:
        results: List[RuleResult] = []
        now = event.occurred_at
        window_start = now - timedelta(minutes=VELOCITY_WINDOW_MINUTES)

        recent_events = (
            db.query(Event)
            .filter(
                Event.tenant_id == event.tenant_id,
                Event.account_id == event.account_id,
                Event.occurred_at >= window_start,
                Event.id != event.id,
            )
            .order_by(Event.occurred_at.desc())
            .all()
        )

        if len(recent_events) >= VELOCITY_THRESHOLD:
            results.append(
                RuleResult(
                    name="velocity",
                    score=20.0,
                    reason=f"High velocity: {len(recent_events) + 1} events in {VELOCITY_WINDOW_MINUTES}m",
                )
            )

        if event.amount >= AMOUNT_THRESHOLD:
            results.append(
                RuleResult(
                    name="amount",
                    score=25.0,
                    reason=f"High amount: {event.amount:.2f} {event.currency}",
                )
            )

        if recent_events and event.device_id:
            last_device = recent_events[0].device_id
            if last_device and last_device != event.device_id:
                results.append(
                    RuleResult(
                        name="device_mismatch",
                        score=15.0,
                        reason="Device mismatch from recent activity",
                    )
                )

        if recent_events:
            prev = recent_events[0]
            if (
                prev.latitude is not None
                and prev.longitude is not None
                and event.latitude is not None
                and event.longitude is not None
            ):
                distance_km = haversine_km(prev.latitude, prev.longitude, event.latitude, event.longitude)
                hours = max((event.occurred_at - prev.occurred_at).total_seconds() / 3600, 0.01)
                speed = distance_km / hours
                if speed > IMPOSSIBLE_TRAVEL_KMH:
                    results.append(
                        RuleResult(
                            name="impossible_travel",
                            score=30.0,
                            reason=f"Impossible travel: {distance_km:.0f} km in {hours:.2f}h",
                        )
                    )

        return results
