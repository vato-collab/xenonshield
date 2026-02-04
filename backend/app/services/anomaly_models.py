from __future__ import annotations

from collections import deque, defaultdict
from dataclasses import dataclass, field
from typing import Deque, Dict, List, Tuple

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import RobustScaler

from .features import event_to_features, FEATURE_NAMES
from ..core.config import settings


@dataclass
class TenantModelState:
    window_size: int
    min_train_samples: int
    refit_interval: int
    events: Deque[Dict]
    scaler: RobustScaler | None = None
    model: IsolationForest | None = None
    autoencoder: MLPRegressor | None = None
    seen: int = 0


@dataclass
class TimeSeriesState:
    window: int = 30
    values: Deque[float] = field(default_factory=lambda: deque(maxlen=60))


class ModelRegistry:
    def __init__(self, window_size: int, min_train_samples: int, refit_interval: int) -> None:
        self.window_size = window_size
        self.min_train_samples = min_train_samples
        self.refit_interval = refit_interval
        self.tenant_models: Dict[str, TenantModelState] = {}
        self.account_series: Dict[Tuple[str, str], TimeSeriesState] = defaultdict(TimeSeriesState)

    def _get_tenant_state(self, tenant_id: str) -> TenantModelState:
        if tenant_id not in self.tenant_models:
            self.tenant_models[tenant_id] = TenantModelState(
                window_size=self.window_size,
                min_train_samples=self.min_train_samples,
                refit_interval=self.refit_interval,
                events=deque(maxlen=self.window_size),
            )
        return self.tenant_models[tenant_id]

    def update_and_score(self, tenant_id: str, event_dict: Dict) -> Dict[str, object]:
        state = self._get_tenant_state(tenant_id)
        state.events.append(event_dict)
        state.seen += 1

        features = event_to_features(event_dict).reshape(1, -1)
        scores: Dict[str, object] = {}

        if len(state.events) >= state.min_train_samples:
            if state.model is None or state.seen % state.refit_interval == 0:
                matrix = np.vstack([event_to_features(ev) for ev in state.events])
                state.scaler = RobustScaler().fit(matrix)
                scaled = state.scaler.transform(matrix)
                state.model = IsolationForest(n_estimators=200, contamination=0.05, random_state=42)
                state.model.fit(scaled)
                if settings.autoencoder_enabled:
                    state.autoencoder = MLPRegressor(
                        hidden_layer_sizes=(12, 6, 12),
                        activation="relu",
                        max_iter=200,
                        random_state=42,
                    )
                    state.autoencoder.fit(scaled, scaled)

            if state.model and state.scaler:
                scaled_point = state.scaler.transform(features)
                decision = state.model.decision_function(scaled_point)[0]
                anomaly_score = max(0.0, min(1.0, 1 - (decision + 0.5)))
                scores["isolation_forest"] = anomaly_score
                if settings.autoencoder_enabled and state.autoencoder is not None:
                    reconstruction = state.autoencoder.predict(scaled_point)[0]
                    error = np.mean(np.square(reconstruction - scaled_point[0]))
                    scores["autoencoder"] = min(error * 2.5, 1.0)
                z = np.abs(scaled_point[0])
                contrib = {name: float(min(1.0, val / 4.0)) for name, val in zip(FEATURE_NAMES, z)}
                scores["feature_contrib"] = contrib

        account_key = (tenant_id, event_dict["account_id"])
        series = self.account_series[account_key]
        series.values.append(event_dict["amount"])

        if len(series.values) >= 10:
            arr = np.array(series.values)
            mean = arr.mean()
            std = arr.std() if arr.std() > 0 else 1.0
            z = abs((event_dict["amount"] - mean) / std)
            scores["rolling_z"] = min(z / 5.0, 1.0)

        if len(series.values) >= 20:
            mid = len(series.values) // 2
            first = np.array(list(series.values)[:mid])
            second = np.array(list(series.values)[mid:])
            change = abs(first.mean() - second.mean())
            baseline = first.std() if first.std() > 0 else 1.0
            scores["change_point"] = min(change / (baseline * 3), 1.0)

        return scores


registry: ModelRegistry | None = None


def get_registry(window_size: int, min_train_samples: int, refit_interval: int) -> ModelRegistry:
    global registry
    if registry is None:
        registry = ModelRegistry(window_size, min_train_samples, refit_interval)
    return registry
