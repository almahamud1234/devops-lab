#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
test -f "$BASE_DIR/app/Dockerfile"
test -f "$BASE_DIR/app/server.py"
test -f "$BASE_DIR/nginx/nginx.conf"
test -f "$BASE_DIR/docker-compose.yml"
test -f "$BASE_DIR/k8s/production-stack.yaml"
test -f "$BASE_DIR/monitoring/prometheus-capstone.yml"
grep -q "appuser" "$BASE_DIR/app/Dockerfile"
echo "[OK] Project 01 static structure & non-root security verified."
