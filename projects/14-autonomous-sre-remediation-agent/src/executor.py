"""Safe dry-run and controlled execution runner with structured audit output."""

from datetime import datetime, timezone
import json
import subprocess
from typing import Any, Dict
from .models import RemediationPlan


def execute_plan(plan: RemediationPlan, dry_run: bool = True, approved: bool = False) -> Dict[str, Any]:
    timestamp = datetime.now(timezone.utc).isoformat()
    top_hyp = plan.top_hypothesis
    audit: Dict[str, Any] = {
        "timestamp_utc": timestamp,
        "service": plan.incident.service,
        "namespace": plan.incident.namespace,
        "alert": plan.incident.alert_name,
        "top_hypothesis": top_hyp.cause_id if top_hyp else None,
        "confidence": top_hyp.confidence if top_hyp else 0.0,
        "policy_decision": plan.policy.decision_type,
        "policy_reason": plan.policy.reason,
        "command": plan.command,
        "dry_run": dry_run,
        "executed": False,
        "status": plan.policy.decision_type,
        "diagnostic_commands": plan.diagnostic_commands,
        "verification_steps": plan.verification_steps,
    }

    if not plan.policy.allowed or not plan.command:
        audit["status"] = plan.policy.decision_type if not plan.policy.allowed else "diagnostics_only"
        return audit

    if plan.requires_human_approval and not approved:
        audit["status"] = "pending_human_approval"
        return audit

    if dry_run:
        audit["status"] = "dry_run_ready"
        return audit

    proc = subprocess.run(
        plan.command,
        shell=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    audit["executed"] = True
    audit["returncode"] = proc.returncode
    audit["stdout"] = proc.stdout.strip()
    audit["stderr"] = proc.stderr.strip()
    audit["status"] = "succeeded" if proc.returncode == 0 else "failed"
    return audit


def format_audit_json(audit: Dict[str, Any]) -> str:
    return json.dumps(audit, indent=2)
