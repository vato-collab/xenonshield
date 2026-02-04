from typing import Optional

from ..models.alert import Alert


SEVERITY_ASSIGNMENT = {
    "CRITICAL": "senior-analyst",
    "HIGH": "senior-analyst",
    "MED": "analyst",
    "LOW": "queue",
}


def auto_assign(alert: Alert) -> Optional[str]:
    assignee = SEVERITY_ASSIGNMENT.get(alert.severity)
    if assignee:
        alert.assignee = assignee
        if alert.status == "open":
            alert.status = "in_review"
    return assignee
