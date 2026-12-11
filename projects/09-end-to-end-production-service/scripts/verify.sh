#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

for f in \
  "${ROOT_DIR}/README.md" \
  "${ROOT_DIR}/Dockerfile" \
  "${ROOT_DIR}/app/main.py" \
  "${ROOT_DIR}/tests/test_service.py" \
  "${ROOT_DIR}/k8s/deployment.yaml" \
  "${ROOT_DIR}/monitoring/prometheus-scrape.yaml"; do
  test -f "$f"
done

python3 -m py_compile "${ROOT_DIR}/app/main.py" "${ROOT_DIR}/tests/test_service.py"
PYTHONPATH="${ROOT_DIR}" python3 -m unittest discover -s "${ROOT_DIR}/tests" -v

grep -q "USER 10001:10001" "${ROOT_DIR}/Dockerfile"
grep -q "readOnlyRootFilesystem: true" "${ROOT_DIR}/k8s/deployment.yaml"
grep -q "maxUnavailable: 0" "${ROOT_DIR}/k8s/deployment.yaml"
grep -q "HorizontalPodAutoscaler" "${ROOT_DIR}/k8s/deployment.yaml"
grep -q "NetworkPolicy" "${ROOT_DIR}/k8s/deployment.yaml"

echo "[OK] Project 09 End-to-End Production Order Service verified."
