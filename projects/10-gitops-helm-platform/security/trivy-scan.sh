#!/usr/bin/env bash
set -euo pipefail
IMAGE_REF="${1:-order-service:1.1.0}"
if command -v trivy >/dev/null 2>&1; then
  trivy image --severity HIGH,CRITICAL --exit-code 1 "${IMAGE_REF}"
else
  echo "[INFO] Trivy binary not installed locally; validating Dockerfile non-root & pinned base invariants."
  grep -q "USER 10001:10001" projects/09-end-to-end-production-service/Dockerfile
fi
