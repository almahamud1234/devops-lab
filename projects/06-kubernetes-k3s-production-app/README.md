# Project 06: Kubernetes / K3s Production Workload, Probes & Ingress

---

## 1. Project Overview

Deploying containers to Kubernetes or K3s without resource requests/limits, readiness probes, and structured Service/Ingress routing risks noisy-neighbor contention and premature traffic routing to unready pods. This project defines a baseline production deployment (`k8s/deployment.yaml`) and traffic exposure (`k8s/service-ingress.yaml`) with automated invariant checks.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| Production Deployment | `k8s/deployment.yaml` | Configures `2` replicas, CPU/memory requests and limits, and HTTP readiness probes to gate traffic safely. |
| Service & Ingress | `k8s/service-ingress.yaml` | Decouples pod IPs behind a stable `Service` and routes HTTP traffic via `Ingress`. |
| Verification Gate | `scripts/verify.sh` | Checks probe definitions, resource limits, Ingress manifests, and overall structure. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/06-kubernetes-k3s-production-app/scripts/verify.sh
```

* **Pod stuck in `Pending`:** Check node CPU/memory capacity and `kubectl describe pod` events against requested resources.
* **Pod restarts with `OOMKilled`:** Review actual memory usage and tune container memory limits rather than leaving limits unbounded.
