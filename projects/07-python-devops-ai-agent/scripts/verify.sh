#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

test -f "${ROOT_DIR}/agent/tools.py"
test -f "${ROOT_DIR}/agent/core.py"
test -f "${ROOT_DIR}/agent/cli.py"
test -f "${ROOT_DIR}/tests/test_agent.py"
test -f "${ROOT_DIR}/README.md"

python3 -m py_compile "${ROOT_DIR}/agent/tools.py" "${ROOT_DIR}/agent/core.py" "${ROOT_DIR}/agent/cli.py"
PYTHONPATH="${ROOT_DIR}" python3 -m unittest discover -s "${ROOT_DIR}/tests" -v
PYTHONPATH="${ROOT_DIR}" python3 -m agent.cli --goal "Verify DevOps agent pipeline" >/dev/null

echo "[OK] Project 07 Python DevOps AI Agent verified."
