from typing import Optional
from typing import Any, Dict, List
from .models import IncidentContext, PolicyDecision, RootCauseHypothesis


class GuardrailPolicyEngine:
    """Evaluates safety guardrails before allowing automated or human-approved remediation."""

    def __init__(self, config: Dict[str, Any]) -> None:
        guardrails = config.get("guardrails", {})
        self.max_per_hour: int = int(guardrails.get("max_auto_remediations_per_hour", 5))
        self.cooldown_seconds: float = float(guardrails.get("cooldown_seconds_per_service", 300))
        self.protected_namespaces: List[str] = list(guardrails.get("protected_namespaces", ["kube-system"]))
        self.critical_requires_approval: bool = bool(guardrails.get("critical_blast_radius_requires_approval", True))
        self.min_confidence: float = float(guardrails.get("min_confidence_for_auto", 0.70))

    def evaluate(self, ctx: IncidentContext, top_hypothesis: Optional[RootCauseHypothesis]) -> PolicyDecision:
        passed: List[str] = []
        failed: List[str] = []

        if ctx.namespace in self.protected_namespaces:
            failed.append(f"namespace {ctx.namespace!r} is in protected_namespaces")
        else:
            passed.append("namespace_not_protected")

        if ctx.recent_remediations_1h >= self.max_per_hour:
            failed.append(f"hourly remediation cap reached ({ctx.recent_remediations_1h}/{self.max_per_hour})")
        else:
            passed.append("hourly_rate_limit_ok")

        if (
            ctx.seconds_since_last_remediation is not None
            and ctx.seconds_since_last_remediation < self.cooldown_seconds
        ):
            failed.append(
                f"cooldown active ({ctx.seconds_since_last_remediation:.0f}s < {self.cooldown_seconds:.0f}s)"
            )
        else:
            passed.append("cooldown_window_ok")

        if failed:
            decision_type = "block_cooldown" if any("cooldown" in f or "cap" in f for f in failed) else "escalate_manual"
            return PolicyDecision(
                allowed=False,
                decision_type=decision_type,
                reason="; ".join(failed),
                checks_passed=passed,
                checks_failed=failed,
            )

        if top_hypothesis is None or top_hypothesis.confidence < self.min_confidence or not top_hypothesis.suggested_playbook:
            return PolicyDecision(
                allowed=False,
                decision_type="escalate_manual",
                reason=f"Top hypothesis confidence ({top_hypothesis.confidence if top_hypothesis else 0.0:.2f}) below threshold ({self.min_confidence:.2f})",
                checks_passed=passed,
                checks_failed=["confidence_threshold_not_met"],
            )

        if top_hypothesis.suggested_playbook == "rollback_deployment":
            passed.append("rollback_guarded_with_approval")
            return PolicyDecision(
                allowed=True,
                decision_type="require_approval",
                reason="Deployment rollback identified; human approval required before reverting production revision.",
                checks_passed=passed,
                checks_failed=[],
            )

        if self.critical_requires_approval and ctx.blast_radius_tier == "critical":
            passed.append("blast_radius_checked")
            return PolicyDecision(
                allowed=True,
                decision_type="require_approval",
                reason="Service has critical blast radius; human approval required prior to mutation.",
                checks_passed=passed,
                checks_failed=[],
            )

        passed.append("confidence_and_blast_radius_ok")
        return PolicyDecision(
            allowed=True,
            decision_type="auto_execute",
            reason=f"All guardrails passed for playbook {top_hypothesis.suggested_playbook!r}.",
            checks_passed=passed,
            checks_failed=[],
        )
