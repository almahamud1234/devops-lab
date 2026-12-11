#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHART_DIR="${ROOT_DIR}/charts/order-service"
for f in "${ROOT_DIR}/README.md" "${CHART_DIR}/Chart.yaml" "${CHART_DIR}/values.yaml" "${CHART_DIR}/values-dev.yaml" "${CHART_DIR}/values-prod.yaml" "${CHART_DIR}/templates/deployment.yaml"; do
  test -f "$f"
done
grep -q "maxUnavailable: 0" "${CHART_DIR}/templates/deployment.yaml"
grep -q "readOnlyRootFilesystem: true" "${CHART_DIR}/templates/deployment.yaml"
echo "[OK] Project 10 Helm chart verified."
