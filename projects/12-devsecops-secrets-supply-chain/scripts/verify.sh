#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
for f in README.md k8s/cluster-secret-store.yaml k8s/external-secret-db.yaml k8s/hardened-order-deployment.yaml policies/container-security-policy.yaml scripts/generate-sbom-and-verify.sh; do
  test -f "$f"
done
if grep -rnE "(password|secret|api_key|token)[[:space:]]*[:=][[:space:]]*[\"'][^\"']{6,}" k8s policies; then
  echo "[FAIL] Potential plaintext secret found in manifests!"
  exit 1
fi
grep -q "refreshInterval: 1h" k8s/external-secret-db.yaml
grep -q "readOnlyRootFilesystem: true" k8s/hardened-order-deployment.yaml
grep -q "runAsNonRoot: true" policies/container-security-policy.yaml
bash scripts/generate-sbom-and-verify.sh order-service:1.1.0
echo "[OK] Project 12 full enterprise DevSecOps stack verified."
