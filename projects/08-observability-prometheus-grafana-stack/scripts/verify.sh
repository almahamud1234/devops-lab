#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
test -f prometheus/alerts.yml
test -f grafana/dashboard-overview.json
grep -q "HighHttpErrorRate" prometheus/alerts.yml
python3 -m json.tool grafana/dashboard-overview.json >/dev/null
echo "[OK] Project 08 Prometheus and Grafana observability stack verified."
