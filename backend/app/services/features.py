from __future__ import annotations

from datetime import datetime
from typing import Dict, List

import numpy as np


FEATURE_NAMES = [
    "amount",
    "amount_log",
    "hour",
    "dow",
    "country_risk",
    "device_bucket",
    "merchant_bucket",
]

COUNTRY_RISK = {
    "US": 0.2,
    "CA": 0.2,
    "GB": 0.25,
    "DE": 0.25,
    "FR": 0.3,
    "NG": 0.8,
    "RU": 0.75,
    "CN": 0.6,
    "BR": 0.55,
    "IN": 0.5,
}


def _hash_bucket(value: str | None, buckets: int = 20) -> float:
    if not value:
        return 0.0
    return float(abs(hash(value)) % buckets) / buckets


def event_to_features(event: Dict) -> np.ndarray:
    occurred_at: datetime = event["occurred_at"]
    hour = occurred_at.hour / 23.0
    dow = occurred_at.weekday() / 6.0
    country_risk = COUNTRY_RISK.get(event.get("country"), 0.4)
    device_bucket = _hash_bucket(event.get("device_id"))
    merchant_bucket = _hash_bucket(event.get("merchant_id"))
    amount = event.get("amount", 0.0)
    amount_log = np.log1p(amount) / 10.0

    return np.array([amount, amount_log, hour, dow, country_risk, device_bucket, merchant_bucket], dtype=float)


def stack_features(events: List[Dict]) -> np.ndarray:
    return np.vstack([event_to_features(event) for event in events]) if events else np.empty((0, 7))
