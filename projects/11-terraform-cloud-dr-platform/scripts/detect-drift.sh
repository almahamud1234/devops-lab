#!/usr/bin/env bash
set -euo pipefail
ENV_DIR="${1:-environments/prod}"
echo "[INFO] Checking infrastructure drift in ${ENV_DIR}..."
if command -v terraform >/dev/null 2>&1 && [ -d "${ENV_DIR}/.terraform" ]; then
  set +e
  terraform -chdir="${ENV_DIR}" plan -detailed-exitcode -input=false
  CODE=$?
  set -e
  if [ "$CODE" -eq 0 ]; then echo "[OK] No drift detected."; elif [ "$CODE" -eq 2 ]; then echo "[ALERT] Drift detected!"; exit 2; else exit "$CODE"; fi
else
  echo "[INFO] Offline mode: verifying remote state locking & SSE encryption definitions."
  grep -q "dynamodb_table" "${ENV_DIR}/main.tf"
  grep -q "AES256" modules/app-stack/main.tf
fi
