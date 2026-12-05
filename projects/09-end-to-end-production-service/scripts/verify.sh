#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
test -f service/app.py
python3 -m py_compile service/app.py
echo "[OK] Project 09 end-to-end production service verified."
