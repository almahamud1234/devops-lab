"""Config-driven SRE triage engine with optional LLM reasoning augmentation."""

from dataclasses import asdict
from typing import Any, Dict, List, Optional
from .llm_adapter import LLMTriageAdapter
from .models import IncidentContext, RemediationPlan, RootCauseHypothesis


def _resolve_field(ctx: IncidentContext, field_path: str) -> Any:
    current: Any = ctx
    for part in field_path.split("."):
        if isinstance(current, dict):
            current = current.get(part)
        else:
            current = getattr(current, part, None)
        if current is None:
            return None
    return current


def _compare(actual: Any, op: str, expected: Any) -> bool:
    if actual is None:
        return False
    if op == "gte":
        return actual >= expected
    if op == "lte":
        return actual <= expected
    if op == "gt":
        return actual > expected
    if op == "lt":
        return actual < expected
    if op == "eq":
        return actual == expected
    return False


class ConfigDrivenSRETriageEngine:
    def __init__(self, rules_config: Dict[str, Any], llm_adapter: Optional[LLMTriageAdapter] = None) -> None:
        self.rules: List[Dict[str, Any]] = list(rules_config.get("rules", []))
        self.llm = llm_adapter or LLMTriageAdapter()

    def score(self, ctx: IncidentContext) -> List[RootCauseHypothesis]:
        hypotheses: List[RootCauseHypothesis] = []

        for rule in self.rules:
            conds = rule.get("conditions", [])
            results = []
            evidence: List[str] = []
            confidence = float(rule.get("base_confidence", 0.0))

            for c in conds:
                val = _resolve_field(ctx, c["field"])
                matched = _compare(val, c["op"], c["value"])
                results.append(matched)
                if matched:
                    evidence.append(f"{c['field']}={val} ({c['op']} {c['value']})")
                    confidence += float(c.get("bonus", 0.0))

            match_mode = rule.get("match_mode", "all")
            triggered = all(results) if match_mode == "all" else any(results)
            if not triggered or not results:
                continue

            for bc in rule.get("bonus_conditions", []):
                bval = _resolve_field(ctx, bc["field"])
                if _compare(bval, bc["op"], bc["value"]):
                    evidence.append(f"{bc['field']}={bval} ({bc['op']} {bc['value']})")
                    confidence += float(bc.get("bonus", 0.0))

            max_conf = float(rule.get("max_confidence", 1.0))
            hypotheses.append(
                RootCauseHypothesis(
                    cause_id=rule["cause_id"],
                    title=rule["title"],
                    confidence=round(min(max_conf, confidence), 2),
                    evidence=evidence,
                    suggested_playbook=rule.get("playbook"),
                )
            )

        if not hypotheses:
            hypotheses.append(
                RootCauseHypothesis(
                    cause_id="indeterminate_anomaly",
                    title="No configured rule matched with high confidence",
                    confidence=0.0,
                    evidence=[f"alert={ctx.alert_name} on service={ctx.service}"],
                    suggested_playbook=None,
                )
            )

        hypotheses.sort(key=lambda h: h.confidence, reverse=True)

        llm_insight = self.llm.analyze_incident(
            asdict(ctx),
            [asdict(h) for h in hypotheses],
        )
        if isinstance(llm_insight, dict):
            selected_id = llm_insight.get("selected_cause_id")
            adj = float(llm_insight.get("confidence_adjustment", 0.0) or 0.0)
            reasoning = llm_insight.get("reasoning")
            for h in hypotheses:
                if h.cause_id == selected_id:
                    h.confidence = round(max(0.0, min(1.0, h.confidence + adj)), 2)
                    if reasoning:
                        h.evidence.append(f"llm_reasoning: {reasoning}")
            hypotheses.sort(key=lambda h: h.confidence, reverse=True)

        return hypotheses


def build_remediation_plan(
    ctx: IncidentContext,
    hypotheses: List[RootCauseHypothesis],
    policy_decision,
    playbooks_config: Dict[str, Any],
    min_confidence: float,
) -> RemediationPlan:
    top = hypotheses[0] if hypotheses else None
    playbooks_map: Dict[str, Any] = playbooks_config.get("playbooks", {})

    diagnostics = [
        cmd.format(service=ctx.service, namespace=ctx.namespace)
        for cmd in playbooks_config.get("diagnostics", [])
    ]
    verification = [
        step.format(service=ctx.service, namespace=ctx.namespace)
        for step in playbooks_config.get("verification", [])
    ]

    command: Optional[str] = None
    rollback_command: Optional[str] = None
    requires_approval = False

    if top and top.confidence >= min_confidence and top.suggested_playbook:
        pb = playbooks_map.get(top.suggested_playbook)
        if pb:
            command = pb["command"].format(service=ctx.service, namespace=ctx.namespace)
            if "rollback" in top.suggested_playbook:
                rollback_command = command
            requires_approval = bool(pb.get("requires_approval", False)) or (ctx.blast_radius_tier == "critical")

    if not policy_decision.allowed:
        requires_approval = True

    return RemediationPlan(
        incident=ctx,
        hypotheses=hypotheses,
        top_hypothesis=top,
        policy=policy_decision,
        command=command,
        rollback_command=rollback_command,
        diagnostic_commands=diagnostics,
        verification_steps=verification,
        requires_human_approval=requires_approval,
    )
