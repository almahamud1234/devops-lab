#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
REPO_ROOT="$(cd "$BASE_DIR/../.." && pwd)"

test -f "$BASE_DIR/.github/workflows/ci.yml"
test -f "$REPO_ROOT/.github/workflows/ci.yml"
test -f "$BASE_DIR/.env.example"
test -f "$BASE_DIR/README.md"
grep -q "permissions:" "$BASE_DIR/.github/workflows/ci.yml"
grep -q "concurrency:" "$BASE_DIR/.github/workflows/ci.yml"
grep -q "check-hygiene.sh" "$BASE_DIR/.github/workflows/ci.yml"
diff -u "$BASE_DIR/.github/workflows/ci.yml" "$REPO_ROOT/.github/workflows/ci.yml"
echo "[OK] Project 05 & Root GitHub Actions CI gates verified."
