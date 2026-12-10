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
    for p in sorted(projects_dir.iterdir()):
        if p.is_dir():
            has_readme = (p / "README.md").is_file()
            has_verify = (p / "scripts" / "verify.sh").is_file()
            items.append({"name": p.name, "readme": has_readme, "verify_script": has_verify})
    return {"ok": True, "project_count": len(items), "projects": items}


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
