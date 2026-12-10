#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
test -f "$BASE_DIR/docker-compose.yml"
test -f "$BASE_DIR/.env.example"
test -f "$BASE_DIR/api/Dockerfile"
test -f "$BASE_DIR/api/app.py"
test -f "$BASE_DIR/nginx/nginx.conf"
grep -q "pg_data" "$BASE_DIR/docker-compose.yml"
grep -q "redis_data" "$BASE_DIR/docker-compose.yml"
grep -q "service_healthy" "$BASE_DIR/docker-compose.yml"
echo "[OK] Project 04 microservices compose stack, healthchecks, and volumes verified."
