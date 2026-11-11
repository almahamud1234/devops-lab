#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
bash scripts/smoke-test.sh
echo "[OK] Project 01 enterprise production web platform verified."
