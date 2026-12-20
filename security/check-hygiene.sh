#!/usr/bin/env bash
set -euo pipefail

echo "Checking for obvious hardcoded private keys or AWS access key patterns..."
if grep -rnE --exclude-dir=.git --exclude-dir=.terraform 'AKIA[0-9A-Z]{16}|BEGIN (RSA|EC|OPENSSH) PRIVATE KEY' .; then
  echo "ERROR: Potential secret pattern detected!"
  exit 1
fi

echo "Checking that .gitignore protects .env and Terraform state files..."
grep -qE '\.env|tfstate' .gitignore

echo "Security hygiene check passed!"
