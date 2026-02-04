from datetime import datetime, timedelta

from app.core.security import hash_password
from app.models.user import User
from app.models.tenant import Tenant


def _auth_headers(client, username: str, password: str):
    resp = client.post("/api/auth/login", json={"username": username, "password": password})
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_ingest_creates_alert(client, db_session):
    db_session.add(User(username="analyst", hashed_password=hash_password("testpass"), role="analyst"))
    db_session.add(Tenant(tenant_id="orion-bank", name="Orion Bank"))
    db_session.commit()

    headers = _auth_headers(client, "analyst", "testpass")

    base_payload = {
        "tenant_id": "orion-bank",
        "account_id": "acct-9",
        "currency": "USD",
        "device_id": "ios",
        "ip_address": "10.0.0.1",
        "country": "US",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "merchant_id": "AURORA",
    }

    prev = {
        **base_payload,
        "event_id": "evt-prev",
        "amount": 50,
        "occurred_at": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
    }

    resp_prev = client.post("/api/events", json=prev, headers=headers)
    assert resp_prev.status_code == 200

    current = {
        **base_payload,
        "event_id": "evt-now",
        "amount": 9000,
        "device_id": "android",
        "latitude": 1.3521,
        "longitude": 103.8198,
        "country": "SG",
        "occurred_at": datetime.utcnow().isoformat(),
    }

    resp = client.post("/api/events", json=current, headers=headers)
    assert resp.status_code == 200

    alerts_resp = client.get("/api/alerts", params={"tenant_id": "orion-bank"}, headers=headers)
    assert alerts_resp.status_code == 200
    alerts = alerts_resp.json()
    assert len(alerts) >= 1
