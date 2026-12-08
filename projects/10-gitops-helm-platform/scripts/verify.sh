#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
test -f chart/Chart.yaml
test -f chart/values.yaml
test -f chart/values-prod.yaml
grep -q "replicaCount: 3" chart/values-prod.yaml
echo "[OK] Project 10 GitOps Helm platform verified."
