"""Automated remediation playbooks for common production incidents."""

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class RemediationAction:
    name: str
    command: str
    risk_level: str
    requires_approval: bool
    summary: str


PLAYBOOKS: Dict[str, RemediationAction] = {
    "HighMemoryUsage": RemediationAction(
        name="rolling-restart-deployment",
        command="kubectl rollout restart deployment/{service} -n {namespace}",
        risk_level="low",
        requires_approval=False,
        summary="Perform a rolling restart to reclaim leaked memory without downtime.",
    ),
    "DiskSpaceLow": RemediationAction(
        name="prune-container-logs-and-images",
        command="crictl rmi --prune && find /var/log/pods -name *.log -mtime +7 -delete",
        risk_level="low",
        requires_approval=False,
        summary="Remove unused container images and rotate stale pod logs older than 7 days.",
    ),
    "CrashLoopBackOff": RemediationAction(
        name="rollback-last-deployment",
        command="kubectl rollout undo deployment/{service} -n {namespace}",
        risk_level="high",
        requires_approval=True,
        summary="Roll back deployment to the previous healthy revision (requires human approval).",
    ),
}
