from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from agent.tools import (
    audit_end_to_end_service,
    audit_k8s_stack,
    audit_observability_stack,
    audit_repo_projects,
    run_allowlisted_check,
)


@dataclass
class AgentReport:
    goal: str
    requires_human_approval: bool
    tool_results: dict[str, object]
    summary: str


def run_devops_audit_agent(repo_root: Path, goal: str, approve_mutations: bool = False) -> AgentReport:
    repo_audit = audit_repo_projects(repo_root)
    k8s_audit = audit_k8s_stack(repo_root)
    obs_audit = audit_observability_stack(repo_root)
    svc_audit = audit_end_to_end_service(repo_root)
    git_status = run_allowlisted_check(repo_root, "git_status")
    git_log = run_allowlisted_check(repo_root, "git_recent_commits")

    tool_results = {
        "repo_audit": repo_audit,
        "k8s_audit": k8s_audit,
        "observability_audit": obs_audit,
        "end_to_end_service_audit": svc_audit,
        "git_status": git_status,
        "git_log": git_log,
    }

    needs_approval = not approve_mutations
    count = repo_audit.get("project_count", 0) if isinstance(repo_audit, dict) else 0
    k8s_ok = k8s_audit.get("ok", False) if isinstance(k8s_audit, dict) else False
    obs_ok = obs_audit.get("ok", False) if isinstance(obs_audit, dict) else False

    summary = (
        f"Goal: {goal} | Projects audited: {count} | "
        f"K8s hardening passed: {k8s_ok} | "
        f"Observability passed: {obs_ok} | "
        f"Mutation approval required: {needs_approval}"
    )
    return AgentReport(
        goal=goal,
        requires_human_approval=needs_approval,
        tool_results=tool_results,
        summary=summary,
    )
