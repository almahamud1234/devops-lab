# Project 10: Enterprise GitOps & Multi-Environment Helm Delivery Platform

A production GitOps delivery architecture combining parameterized Helm charts (`dev` vs `prod`), declarative ArgoCD reconciliation (`selfHeal: true`, `prune: true`), and a Trivy container vulnerability gate.

## 1. Architectural Problem & Solution
- **Eliminating Environment Drift:** Instead of duplicating raw Kubernetes manifests across `dev` and `prod`, a single Helm chart (`charts/order-service`) locks non-root security invariants (`UID 10001`, `readOnlyRootFilesystem: true`, `drop: ["ALL"]`, `maxUnavailable: 0`) in templates while isolating sizing overrides in `values-dev.yaml` and `values-prod.yaml`.
- **Declarative GitOps Reconciliation (`argocd/application-prod.yaml`):** ArgoCD continuously monitors `origin/main`. Any manual `kubectl edit` drift in the cluster is automatically reverted (`selfHeal: true`), and deleted resources are cleaned up (`prune: true`).
- **Supply-Chain Security Gate (`security/trivy-scan.sh`):** Blocks images containing `HIGH` or `CRITICAL` vulnerabilities prior to promotion.

## 2. GitOps Reconciliation & Promotion Pipeline

```text
  Git Push (main) ---> [CI Hygiene & Trivy CVE Gate]
                             |
                             v
                 +-----------------------+
                 | ArgoCD Controller     |
                 | (selfHeal + prune)    |
                 +-----------------------+
                    /                 \
     (values-dev.yaml)               (values-prod.yaml)
            v                                 v
  [Dev: 1 Replica, HPA Off]       [Prod: 3 Replicas, HPA 3-10]
```

## 3. Environment Configuration Matrix

| Parameter | `values-dev.yaml` | `values-prod.yaml` | Operational Purpose |
| :--- | :--- | :--- | :--- |
| `replicaCount` | `1` | `3` | Minimizes dev footprint; guarantees multi-pod HA in prod. |
| `autoscaling.enabled` | `false` | `true` (`3`-`10`) | Prevents dev pod churn; absorbs production traffic spikes. |
| `securityContext` | Locked in template | Locked in template | Prevents environment overrides from disabling container hardening. |

## 4. Operational Runbook

```bash
# 1. Verify GitOps manifests, Helm templates, and security controls
./scripts/verify.sh

# 2. Run container vulnerability scan gate
./security/trivy-scan.sh order-service:1.1.0

# 3. Register ArgoCD Application in cluster
kubectl apply -f argocd/application-prod.yaml
```
