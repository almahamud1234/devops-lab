from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class DeploymentContext:
    revision: Optional[str] = None
    minutes_since_deploy: Optional[float] = None
    previous_revision: Optional[str] = None
    is_canary: bool = False


@dataclass
class IncidentContext:
    alert_name: str
    service: str
    namespace: str
    severity: str
    memory_utilization: float = 0.0
    cpu_utilization: float = 0.0
    disk_free_ratio: float = 1.0
    error_rate_5xx: float = 0.0
    p99_latency_ms: float = 0.0
    restarts_15m: int = 0
    oom_kills_1h: int = 0
    blast_radius_tier: str = "standard"  # low | standard | critical
    downstream_services: List[str] = field(default_factory=list)
    recent_remediations_1h: int = 0
    seconds_since_last_remediation: Optional[float] = None
    deployment: DeploymentContext = field(default_factory=DeploymentContext)
    raw_labels: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RootCauseHypothesis:
    cause_id: str
    title: str
    confidence: float
    evidence: List[str]
    suggested_playbook: Optional[str] = None


@dataclass
class PolicyDecision:
    allowed: bool
    decision_type: str  # auto_execute | require_approval | block_cooldown | escalate_manual
    reason: str
    checks_passed: List[str] = field(default_factory=list)
    checks_failed: List[str] = field(default_factory=list)


@dataclass
class RemediationPlan:
    incident: IncidentContext
    hypotheses: List[RootCauseHypothesis]
    top_hypothesis: Optional[RootCauseHypothesis]
    policy: PolicyDecision
    command: Optional[str]
    rollback_command: Optional[str]
    diagnostic_commands: List[str]
    verification_steps: List[str]
    requires_human_approval: bool
