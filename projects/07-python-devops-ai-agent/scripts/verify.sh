#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
test -f agent/triage_agent.py
python3 -m py_compile agent/triage_agent.py
python3 agent/triage_agent.py "502 Bad Gateway from upstream service" | grep -q "upstream-routing"
echo "[OK] Project 07 Python DevOps AI agent verified."
