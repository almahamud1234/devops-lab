#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
test -f agent/classifier.py
python3 -m py_compile agent/classifier.py
OUT=$(python3 agent/classifier.py "Rechnung #104 with MwSt and IBAN DE89370400440532013000 from finance@corp.de")
echo "${OUT}" | grep -q "\"category\": \"invoice\""
echo "${OUT}" | grep -q "\[REDACTED_IBAN\]"
echo "${OUT}" | grep -q "\[REDACTED_EMAIL\]"
echo "[OK] Project 13 AI Document Classification & PII-Redaction Agent verified."
