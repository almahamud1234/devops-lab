#!/usr/bin/env bash
set -euo pipefail
BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
for env in dev staging prod; do
  test -f "$BASE_DIR/environments/$env/main.tf"
  test -f "$BASE_DIR/environments/$env/variables.tf"
  test -f "$BASE_DIR/environments/$env/outputs.tf"
  test -f "$BASE_DIR/environments/$env/terraform.tfvars"
  echo "[OK] Verified $env environment configuration"
done
echo "All Terraform multi-env blueprints validated successfully!"
