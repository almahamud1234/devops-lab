#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
test -f "${ROOT_DIR}/prometheus/prometheus.yml"
test -f "${ROOT_DIR}/prometheus/alerts.yml"
test -f "${ROOT_DIR}/grafana/datasource.yml"
test -f "${ROOT_DIR}/README.md"

grep -q "HighPodRestartRate" "${ROOT_DIR}/prometheus/alerts.yml"
grep -q "HighContainerMemoryPressure" "${ROOT_DIR}/prometheus/alerts.yml"
grep -q "scrape_configs:" "${ROOT_DIR}/prometheus/prometheus.yml"
grep -q "type: prometheus" "${ROOT_DIR}/grafana/datasource.yml"

echo "[OK] Project 08 observability configuration and alert rules verified."
