#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${PROJECT_DIR}"

for f in \
  src/models.py src/telemetry.py src/config_loader.py src/state_store.py \
  src/llm_adapter.py src/agent_engine.py src/policy_engine.py src/executor.py src/cli.py \
  config/policies.yml config/playbooks.yml config/rules.yml \
  payloads/memory-leak.json payloads/bad-deploy-crashloop.json payloads/ambiguous-spike.json \
  tests/test_remediator.py README.md; do
  if [[ ! -s "${f}" ]]; then
    echo "[ERROR] Missing or empty required file: ${f}"
    exit 1
  fi
done

PYTHONPATH="${PROJECT_DIR}" python3 -m unittest discover -s tests -v
PYTHONPATH="${PROJECT_DIR}" python3 -m src.cli --payload-file payloads/memory-leak.json >/dev/null
echo "[OK] Project 14 Autonomous SRE & Incident Auto-Remediation Agent verified."
