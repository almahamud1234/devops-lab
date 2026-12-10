#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MANIFEST="${ROOT_DIR}/k8s/production-stack.yaml"
test -f "${MANIFEST}"
test -f "${ROOT_DIR}/README.md"
for kind in Namespace ConfigMap Secret Deployment Service Ingress HorizontalPodAutoscaler NetworkPolicy; do
  grep -q "kind: ${kind}" "${MANIFEST}" || { echo "Missing kind: ${kind}"; exit 1; }
done
grep -q "readinessProbe:" "${MANIFEST}"
grep -q "livenessProbe:" "${MANIFEST}"
grep -q "runAsNonRoot: true" "${MANIFEST}"
grep -q "allowPrivilegeEscalation: false" "${MANIFEST}"
grep -q "maxUnavailable: 0" "${MANIFEST}"
if command -v kubectl >/dev/null 2>&1; then
  kubectl apply --dry-run=client -f "${MANIFEST}" >/dev/null
fi
echo "[OK] Project 06 Kubernetes production manifests and security controls verified."
