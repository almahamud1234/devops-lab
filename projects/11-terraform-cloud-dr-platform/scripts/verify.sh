#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
for f in README.md modules/app-stack/main.tf modules/app-stack/variables.tf modules/app-stack/outputs.tf modules/app-stack/versions.tf modules/observability-dr/main.tf environments/prod/main.tf environments/staging/main.tf scripts/detect-drift.sh; do
  test -f "$f"
done
if find . -name "*.tfstate*" -o -name ".terraform" | grep -q .; then
  echo "[FAIL] Terraform state or .terraform cache found inside repo!"
  exit 1
fi
bash scripts/detect-drift.sh environments/prod
echo "[OK] Project 11 full enterprise Terraform & DR platform verified."
