"""CLI runner for Project 14 Autonomous SRE & Incident Auto-Remediation Agent."""

import argparse
import json
from pathlib import Path
import sys
from typing import Any, Dict, Optional
from .agent_engine import ConfigDrivenSRETriageEngine, build_remediation_plan
from .config_loader import load_all_configs
from .executor import execute_plan, format_audit_json
from .llm_adapter import LLMTriageAdapter
from .policy_engine import GuardrailPolicyEngine
from .state_store import RemediationStateStore
from .telemetry import build_incident_context


def run_triage_payload(
    payload: Dict[str, Any],
    project_root: Path,
    state_db: Optional[Path] = None,
    approved: bool = False,
    record_state: bool = False,
) -> Dict[str, Any]:
    configs = load_all_configs(project_root / "config")
    ctx = build_incident_context(payload)

    store_path = state_db or (project_root / ".state" / "remediations.sqlite3")
    store = RemediationStateStore(store_path)
    count_1h, elapsed_s = store.get_service_window_stats(ctx.service, ctx.namespace)
    if count_1h > 0:
        ctx.recent_remediations_1h = max(ctx.recent_remediations_1h, count_1h)
    if elapsed_s is not None:
        ctx.seconds_since_last_remediation = (
            elapsed_s
            if ctx.seconds_since_last_remediation is None
            else min(ctx.seconds_since_last_remediation, elapsed_s)
        )

    policy_engine = GuardrailPolicyEngine(configs["policies"])
    triage_engine = ConfigDrivenSRETriageEngine(configs["rules"], llm_adapter=LLMTriageAdapter())

    hypotheses = triage_engine.score(ctx)
    top_hyp = hypotheses[0] if hypotheses else None
    policy_decision = policy_engine.evaluate(ctx, top_hyp)
    plan = build_remediation_plan(
        ctx=ctx,
        hypotheses=hypotheses,
        policy_decision=policy_decision,
        playbooks_config=configs["playbooks"],
        min_confidence=policy_engine.min_confidence,
    )
    audit = execute_plan(plan, dry_run=True, approved=approved)
    audit["llm_provider_active"] = triage_engine.llm.is_enabled()
    audit["hypotheses"] = [
        {
            "cause_id": h.cause_id,
            "title": h.title,
            "confidence": h.confidence,
            "evidence": h.evidence,
            "suggested_playbook": h.suggested_playbook,
        }
        for h in hypotheses
    ]

    if record_state and plan.policy.allowed and plan.command:
        store.record_event(
            service=ctx.service,
            namespace=ctx.namespace,
            playbook=top_hyp.suggested_playbook if top_hyp and top_hyp.suggested_playbook else "unknown",
            status=audit["status"],
        )

    return audit


def main() -> None:
    parser = argparse.ArgumentParser(description="Autonomous SRE & Incident Auto-Remediation Agent CLI")
    parser.add_argument("--payload-file", type=Path, default=None, help="Path to incident JSON payload")
    parser.add_argument("--state-db", type=Path, default=None, help="Path to SQLite state database")
    parser.add_argument("--approved", action="store_true", help="Mark remediation as human-approved")
    parser.add_argument("--record-state", action="store_true", help="Persist remediation event to SQLite state store")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent
    if args.payload_file:
        payload = json.loads(args.payload_file.read_text(encoding="utf-8"))
    elif not sys.stdin.isatty():
        payload = json.loads(sys.stdin.read())
    else:
        raise SystemExit("Provide --payload-file <path/to/incident.json> or pipe JSON via stdin.")

    result = run_triage_payload(
        payload=payload,
        project_root=project_root,
        state_db=args.state_db,
        approved=args.approved,
        record_state=args.record_state,
    )
    print(format_audit_json(result))


if __name__ == "__main__":
    main()
