from typing import Dict, List, Tuple

from .rule_engine import RuleResult


MODEL_WEIGHTS = {
    "isolation_forest": 40.0,
    "rolling_z": 20.0,
    "change_point": 20.0,
    "autoencoder": 30.0,
}


def combine_scores(rule_results: List[RuleResult], model_scores: Dict[str, object]) -> Tuple[float, List[str], str]:
    score = 0.0
    reasons: List[str] = []

    for rule in rule_results:
        score += rule.score
        reasons.append(rule.reason)

    for name, value in model_scores.items():
        if not isinstance(value, (int, float)):
            continue
        weight = MODEL_WEIGHTS.get(name, 10.0)
        score += weight * float(value)
        if value >= 0.6:
            reasons.append(f"Model anomaly: {name.replace('_', ' ')} ({value:.2f})")

    score = min(100.0, max(0.0, score))

    if score >= 80:
        severity = "CRITICAL"
    elif score >= 60:
        severity = "HIGH"
    elif score >= 35:
        severity = "MED"
    else:
        severity = "LOW"

    if not reasons:
        reasons.append("Baseline risk from behavioral model")

    return score, reasons, severity  # type: ignore[return-value]
