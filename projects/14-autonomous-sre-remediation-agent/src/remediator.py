"""Autonomous SRE incident triage and auto-remediation engine."""

from typing import Any, Dict
from .playbooks import PLAYBOOKS


def triage_and_plan(alert_payload: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze an Alertmanager-style webhook payload and return a safe remediation plan."""
    labels = alert_payload.get("labels", {})
    alert_name = labels.get("alertname", "UnknownAlert")
    service = labels.get("service", "unknown-service")
    namespace = labels.get("namespace", "production")
    severity = labels.get("severity", "warning")

    action = PLAYBOOKS.get(alert_name)
    if action is None:
        return {
            "alert": alert_name,
            "service": service,
            "namespace": namespace,
            "severity": severity,
            "status": "escalated",
            "auto_execute": False,
            "reason": f"No automated playbook registered for alert {alert_name!r}. Escalating to on-call SRE.",
        }

    rendered_cmd = action.command.format(service=service, namespace=namespace)
    auto_execute = (not action.requires_approval) and (severity != "critical" or action.risk_level == "low")

    return {
        "alert": alert_name,
        "service": service,
        "namespace": namespace,
        "severity": severity,
        "status": "auto_remediate" if auto_execute else "awaiting_approval",
        "auto_execute": auto_execute,
        "playbook": action.name,
        "risk_level": action.risk_level,
        "command": rendered_cmd,
        "summary": action.summary,
    }
