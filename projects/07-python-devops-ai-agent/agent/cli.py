from __future__ import annotations

import argparse
import json
from pathlib import Path

from agent.core import run_devops_audit_agent


def main() -> int:
    parser = argparse.ArgumentParser(description="DevOps Troubleshooting & Audit Agent")
    parser.add_argument("--goal", default="Audit repository readiness and Kubernetes controls")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--approve-mutations", action="store_true")
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()

    default_root = Path(__file__).resolve().parents[3]
    repo_root = Path(args.repo_root).resolve() if args.repo_root else default_root

    report = run_devops_audit_agent(
        repo_root=repo_root,
        goal=args.goal,
        approve_mutations=args.approve_mutations,
    )

    if args.as_json:
        print(json.dumps({
            "goal": report.goal,
            "requires_human_approval": report.requires_human_approval,
            "summary": report.summary,
            "tool_results": report.tool_results,
        }, indent=2))
    else:
        print(report.summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
