#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
test -f .github/workflows/ci-cd.yml
grep -q "check-hygiene.sh" .github/workflows/ci-cd.yml
grep -q "pull_request" .github/workflows/ci-cd.yml
echo "[OK] Project 05 GitHub Actions CI/CD workflow architecture verified."
