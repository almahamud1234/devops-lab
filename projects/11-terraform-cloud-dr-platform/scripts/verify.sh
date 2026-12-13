#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
for f in README.md modules/app-stack/versions.tf modules/app-stack/variables.tf modules/app-stack/main.tf modules/app-stack/outputs.tf environments/prod/main.tf scripts/detect-drift.sh; do
  test -f "$f"
done
grep -q "eu-central-1" environments/prod/main.tf
grep -q "GDPR-EU" modules/app-stack/main.tf
grep -q "AES256" modules/app-stack/main.tf
bash scripts/detect-drift.sh environments/prod
echo "[OK] Project 11 Modular Terraform Cloud & Drift Detection verified."
