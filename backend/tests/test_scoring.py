from app.services.rule_engine import RuleResult
from app.services.scoring import combine_scores


def test_combine_scores_severity():
    rules = [RuleResult(name="amount", score=30, reason="High amount")]
    model_scores = {"isolation_forest": 0.8}
    score, reasons, severity = combine_scores(rules, model_scores)

    assert score >= 60
    assert severity in {"HIGH", "CRITICAL"}
    assert any("Model anomaly" in reason for reason in reasons)
