# Project 06: Production Kubernetes (k3s) Application Stack

A hardened, zero-downtime Kubernetes workload deployment designed for lightweight production clusters (`k3s`) and portable across managed Kubernetes platforms (EKS, GKE, AKS).

## Architecture Overview

```text
Client Traffic (HTTP :80) -> Traefik Ingress -> ClusterIP Service (:80 -> :8080) -> Deployment (2..5 Pods, non-root nginx :8080) -> CoreDNS (UDP :53)
```

## Production Engineering Controls

| Control Area | Implementation | Operational Purpose |
| :--- | :--- | :--- |
| **Zero-Downtime Rollouts** | `RollingUpdate` (`maxUnavailable: 0`, `maxSurge: 1`) | Ensures full capacity during deployments and config updates |
| **Pod Security Hardening** | `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`, `automountServiceAccountToken: false` | Enforces Least Privilege and mitigates container breakout blast radius |
| **Health & Self-Healing** | HTTP `readinessProbe` and `livenessProbe` on port `8080` | Removes unready pods from Service endpoints and restarts wedged containers |
| **Resource Governance** | Explicit CPU (`50m`-`200m`) and Memory (`64Mi`-`128Mi`) bounds + `HPA` | Prevents noisy-neighbor starvation and scales automatically under load |
| **Network Segmentation** | `NetworkPolicy` restricting ingress to `:8080` and egress to DNS `:53` | Blocks lateral movement and unauthorized outbound connections |

## Verification & Live Deployment (`ubuntu-lab` `k3s` VM)

```bash
./scripts/verify.sh
kubectl apply -f k8s/production-stack.yaml
kubectl rollout status deployment/web-app -n prod-web --timeout=90s
kubectl get all,ingress,hpa,networkpolicy -n prod-web
curl -i http://localhost/
kubectl delete namespace prod-web
```
