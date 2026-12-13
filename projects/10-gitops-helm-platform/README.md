# Project 10: GitOps & Helm Multi-Environment Packaging Platform

---

## 1. Project Overview

Managing raw Kubernetes manifests across multiple environments quickly becomes repetitive and error-prone as replica counts, image tags, and service parameters diverge. Packaging workloads as a Helm chart (`chart/Chart.yaml`) with environment value files (`chart/values.yaml`, `chart/values-prod.yaml`) enables declarative GitOps rollouts and clean environment overrides.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| Chart Metadata | `chart/Chart.yaml` | Defines chart version, application version, and type (`application`) for consistent release tracking. |
| Base & Prod Values | `chart/values.yaml`, `chart/values-prod.yaml` | Keeps lightweight defaults in `values.yaml` and scales `replicaCount: 3` in `values-prod.yaml` for higher production availability. |
| Verification Gate | `scripts/verify.sh` | Validates Helm chart files, production replica invariants, and required documentation. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/10-gitops-helm-platform/scripts/verify.sh
```

* **Production replica count drift:** Compare `chart/values-prod.yaml` (`replicaCount: 3`) against live cluster state before syncing GitOps releases.
* **Chart lint/template issues:** If `helm` is installed locally, run `helm lint chart` and `helm template platform-release chart -f chart/values-prod.yaml` to inspect rendered manifests.
