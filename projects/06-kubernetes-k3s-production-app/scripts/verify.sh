#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
test -f k8s/deployment.yaml
test -f k8s/service-ingress.yaml
grep -q "readinessProbe" k8s/deployment.yaml
grep -q "limits:" k8s/deployment.yaml
grep -q "kind: Ingress" k8s/service-ingress.yaml
echo "[OK] Project 06 Kubernetes/K3s production workload verified."
