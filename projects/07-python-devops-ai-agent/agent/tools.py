from __future__ import annotations

import subprocess
from pathlib import Path

ALLOWED_READONLY_CMDS: dict[str, list[str]] = {
    "git_status": ["git", "status", "--short"],
    "git_recent_commits": ["git", "log", "-n", "3", "--oneline"],
}


def audit_repo_projects(repo_root: Path) -> dict[str, object]:
    projects_dir = repo_root / "projects"
    if not projects_dir.exists():
        return {"ok": False, "error": "projects directory not found"}
    items = []
    all_complete = True
    for p in sorted(projects_dir.iterdir()):
        if p.is_dir():
            has_readme = (p / "README.md").is_file()
            has_verify = (p / "scripts" / "verify.sh").is_file()
            if not (has_readme and has_verify):
                all_complete = False
            items.append({"name": p.name, "readme": has_readme, "verify_script": has_verify})
    return {"ok": all_complete and len(items) > 0, "project_count": len(items), "projects": items}


def audit_k8s_stack(repo_root: Path) -> dict[str, object]:
    manifest = repo_root / "projects" / "06-kubernetes-k3s-production-app" / "k8s" / "production-stack.yaml"
    if not manifest.is_file():
        return {"ok": False, "error": "production-stack.yaml missing"}
    text = manifest.read_text(encoding="utf-8")
    required_tokens = [
        "runAsNonRoot: true",
        "allowPrivilegeEscalation: false",
        "readinessProbe:",
        "livenessProbe:",
        "HorizontalPodAutoscaler",
        "NetworkPolicy",
    ]
    missing = [tok for tok in required_tokens if tok not in text]
    return {"ok": len(missing) == 0, "missing_controls": missing}


def audit_observability_stack(repo_root: Path) -> dict[str, object]:
    obs_dir = repo_root / "projects" / "08-observability-prometheus-grafana-stack"
    alerts = obs_dir / "prometheus" / "alerts.yml"
    prom = obs_dir / "prometheus" / "prometheus.yml"
    if not (alerts.is_file() and prom.is_file()):
        return {"ok": False, "error": "observability configs missing"}
    text = alerts.read_text(encoding="utf-8")
    required_alerts = ["HighPodRestartRate", "HighContainerMemoryPressure", "runbook:"]
    missing = [tok for tok in required_alerts if tok not in text]
    return {"ok": len(missing) == 0, "missing_controls": missing}




def audit_end_to_end_service(repo_root: Path) -> dict[str, object]:
    svc_dir = repo_root / "projects" / "09-end-to-end-production-service"
    dockerfile = svc_dir / "Dockerfile"
    k8s = svc_dir / "k8s" / "deployment.yaml"
    if not (dockerfile.is_file() and k8s.is_file()):
        return {"ok": False, "error": "project 09 files missing"}
    d_text = dockerfile.read_text(encoding="utf-8")
    k_text = k8s.read_text(encoding="utf-8")
    missing = [tok for tok in ["readOnlyRootFilesystem: true", "maxUnavailable: 0", "NetworkPolicy"] if tok not in k_text]
    if "USER 10001:10001" not in d_text:
        missing.append("USER 10001:10001")
    return {"ok": len(missing) == 0, "missing_controls": missing}

def run_allowlisted_check(repo_root: Path, check_name: str) -> dict[str, object]:
    cmd = ALLOWED_READONLY_CMDS.get(check_name)
    if not cmd:
        return {"ok": False, "error": f"Command not allowlisted: {check_name}"}
    proc = subprocess.run(cmd, cwd=repo_root, capture_output=True, text=True, timeout=15, check=False)
    return {
        "ok": proc.returncode == 0,
        "command": " ".join(cmd),
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }
