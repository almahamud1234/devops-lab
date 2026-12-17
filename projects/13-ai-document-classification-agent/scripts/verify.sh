#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
python3 -m py_compile agent/pii_redactor.py agent/classifier.py agent/server.py tests/test_pipeline.py
python3 -m unittest tests/test_pipeline.py
test -f deploy/Dockerfile
test -f deploy/k8s-deployment.yaml
test -f prometheus/alerts.yml
grep -q "runAsNonRoot: true" deploy/k8s-deployment.yaml
grep -q "HighHumanReviewFallbackRate" prometheus/alerts.yml
PORT=18090 python3 agent/server.py &
SRV_PID=$!
trap "kill ${SRV_PID} 2>/dev/null || true" EXIT
sleep 1
RESP=$(curl -s -X POST http://127.0.0.1:18090/classify -H "Content-Type: application/json" -d "{\"text\":\"Rechnung 500 EUR MwSt IBAN DE89370400440532013000\"}")
echo "${RESP}" | grep -q "\"category\": \"invoice\""
echo "${RESP}" | grep -q "\[REDACTED_IBAN\]"
curl -s http://127.0.0.1:18090/metrics | grep -q "doc_agent_requests_total 1"
echo "[OK] Project 13 full enterprise AI Document Classification & Routing Platform verified."
