from datetime import datetime, timedelta

from app.models.event import Event
from app.services.rule_engine import RuleEngine


def test_velocity_rule(db_session):
    engine = RuleEngine()
    now = datetime.utcnow()

    for i in range(6):
        event = Event(
            tenant_id="t1",
            event_id=f"e{i}",
            account_id="acct1",
            amount=10,
            currency="USD",
            occurred_at=now - timedelta(minutes=1),
        )
        db_session.add(event)
    db_session.commit()

    new_event = Event(
        tenant_id="t1",
        event_id="e_new",
        account_id="acct1",
        amount=10,
        currency="USD",
        occurred_at=now,
    )
    db_session.add(new_event)
    db_session.commit()

    results = engine.evaluate(db_session, new_event)
    assert any(result.name == "velocity" for result in results)
