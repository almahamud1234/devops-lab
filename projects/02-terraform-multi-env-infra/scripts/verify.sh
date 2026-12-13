#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
test -f modules/network/main.tf
grep -q "10.10.0.0/16" envs/dev.tfvars
grep -q "10.20.0.0/16" envs/prod.tfvars
if find . -name "*.tfstate*" | grep -q .; then echo "[FAIL] tfstate file found!"; exit 1; fi
echo "[OK] Project 02 multi-environment Terraform architecture verified."
