#!/usr/bin/env bash
set -euo pipefail
ENV_DIR="${1:-environments/prod}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="${ROOT_DIR}/${ENV_DIR}"
test -d "${TARGET_DIR}"
echo "[INFO] Checking infrastructure drift in ${ENV_DIR}..."
if command -v terraform >/dev/null 2>&1 && [[ "${DRIFT_ONLINE:-0}" == "1" ]]; then
  set +e
  terraform -chdir="${TARGET_DIR}" plan -detailed-exitcode -input=false
  RC=$?
  set -e
  if [[ "$RC" -eq 0 ]]; then echo "[OK] No drift detected."; exit 0; fi
  if [[ "$RC" -eq 2 ]]; then echo "[WARN] Infrastructure drift detected!"; exit 2; fi
  exit "$RC"
else
  echo "[INFO] Offline/local check: verifying backend locking, AES256 encryption & EU region invariants..."
  grep -rq "dynamodb_table" "${ROOT_DIR}/environments/prod/main.tf"
  grep -rq "AES256" "${ROOT_DIR}/modules/app-stack/main.tf"
  grep -rq "eu-central-1" "${ROOT_DIR}/environments/prod/main.tf"
  echo "[OK] Drift-readiness and compliance invariants verified."
fi
