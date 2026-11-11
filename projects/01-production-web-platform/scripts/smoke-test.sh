#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
grep -q "server_tokens off;" "${ROOT_DIR}/nginx/security-headers.conf"
grep -q "X-Content-Type-Options" "${ROOT_DIR}/nginx/security-headers.conf"
grep -q "web_backend" "${ROOT_DIR}/nginx/upstream.conf"
echo "[OK] Web platform reverse-proxy and security header checks passed."
