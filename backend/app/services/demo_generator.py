from __future__ import annotations

from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random
import uuid


CITIES = [
    ("New York", 40.7128, -74.0060, "US"),
    ("San Francisco", 37.7749, -122.4194, "US"),
    ("London", 51.5074, -0.1278, "GB"),
    ("Frankfurt", 50.1109, 8.6821, "DE"),
    ("Sao Paulo", -23.5505, -46.6333, "BR"),
    ("Lagos", 6.5244, 3.3792, "NG"),
    ("Singapore", 1.3521, 103.8198, "SG"),
]

MERCHANTS = ["AURORA", "NEBULA", "ORBITAL", "STELLAR", "KRYPTON", "PHANTOM"]
DEVICES = ["ios", "android", "web", "terminal"]


def _base_event(tenant_id: str, account_id: str, now: datetime) -> Dict:
    city, lat, lon, country = random.choice(CITIES)
    amount = max(5.0, random.gauss(120, 60))
    return {
        "tenant_id": tenant_id,
        "event_id": str(uuid.uuid4()),
        "account_id": account_id,
        "amount": float(amount),
        "currency": "USD",
        "device_id": random.choice(DEVICES),
        "ip_address": f"10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}",
        "country": country,
        "latitude": lat,
        "longitude": lon,
        "merchant_id": random.choice(MERCHANTS),
        "occurred_at": now,
        "payload": {"city": city},
    }


def generate_events(
    tenant_id: str,
    num_events: int,
    fraud_intensity: float = 0.2,
    seed: Optional[int] = None,
) -> List[Dict]:
    if seed is not None:
        random.seed(seed)

    now = datetime.utcnow()
    events: List[Dict] = []
    accounts = [f"acct_{i:04d}" for i in range(1, 40)]

    for i in range(num_events):
        base_time = now - timedelta(seconds=random.randint(0, 3600))
        account_id = random.choice(accounts)
        event = _base_event(tenant_id, account_id, base_time)

        if random.random() < fraud_intensity:
            pattern = random.choice(["account_takeover", "card_testing", "mule"])

            if pattern == "account_takeover":
                event["device_id"] = "unknown-device"
                city, lat, lon, country = random.choice(CITIES[-2:])
                event["country"] = country
                event["latitude"] = lat
                event["longitude"] = lon
                event["amount"] = float(random.uniform(800, 3000))
                event["payload"]["pattern"] = pattern

            elif pattern == "card_testing":
                event["amount"] = float(random.uniform(5, 20))
                event["merchant_id"] = "CARD_TEST"
                event["payload"]["pattern"] = pattern

            elif pattern == "mule":
                event["amount"] = float(random.uniform(3000, 12000))
                event["merchant_id"] = "MULE_RING"
                event["payload"]["pattern"] = pattern

        events.append(event)

    return events


def generate_attack_burst(tenant_id: str, intensity: int = 20) -> List[Dict]:
    now = datetime.utcnow()
    events: List[Dict] = []
    account_id = "acct_attack"

    for i in range(intensity):
        event = _base_event(tenant_id, account_id, now + timedelta(seconds=i))
        event["amount"] = float(random.uniform(8000, 15000))
        event["device_id"] = "rogue-terminal"
        event["merchant_id"] = "ORBITAL_DARK"
        city, lat, lon, country = CITIES[-1]
        event["country"] = country
        event["latitude"] = lat
        event["longitude"] = lon
        event["payload"]["pattern"] = "attack_burst"
        events.append(event)

    return events
