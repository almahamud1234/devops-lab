#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
test -f compose/docker-compose.yml
grep -q "api-gateway" compose/docker-compose.yml
grep -q "orders-service" compose/docker-compose.yml
grep -q "redis-cache" compose/docker-compose.yml
grep -q "internal: true" compose/docker-compose.yml
echo "[OK] Project 04 microservices compose architecture verified."
