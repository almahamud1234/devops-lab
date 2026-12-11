# Project 06: Hardened Production Kubernetes Application (`k3s`)

A defense-in-depth Kubernetes deployment architecture engineered for lightweight `k3s` clusters and production-equivalent security baselines. This module demonstrates zero-downtime rolling deployments, strict non-root container execution, resource governance, horizontal autoscaling, and default-deny network egress isolation.

## System Architecture & Traffic Flow

```text
                   +----------------------------------------------------+
                   |              Namespace: prod-web                   |
                   |                                                    |
  Client Traffic --+--> [Service: web-app-svc :80 -> targetPort :8080]  |
                   |             |                                      |
                   |             v                                      |
                   |    +----------------------------------------+      |
                   |    | Deployment: web-app (RollingUpdate)    |      |
                   |    |   maxUnavailable: 0 | maxSurge: 1        |      |
                   |    |   +----------------------------------+ |      |
                   |    |   | Container: nginx-unprivileged    | |      |
                   |    |   | - Non-Root (UID 101)             | |      |
                   |    |   | - Capabilities Dropped: ALL      | |      |
                   |    |   | - Readiness & Liveness Probes    | |      |
                   |    |   | - CPU/Memory Requests & Limits   | |      |
                   |    |   +----------------------------------+ |      |
                   |    +----------------------------------------+      |
                   |             ^                        |             |
                   |             |                        v             |
                   |    [HorizontalPodAutoscaler]   [NetworkPolicy]     |
                   |     (2 to 5 Replicas @ 70%)    (Egress: UDP :53)   |
                   +----------------------------------------------------+
```

## Production Security & Reliability Controls

| Control Layer | Configuration | Security & Operational Impact |
| :--- | :--- | :--- |
| **Non-Root Execution** | `nginxinc/nginx-unprivileged` on port `8080` with `runAsNonRoot: true`, `runAsUser: 101` | Eliminates root privileges inside the container while Service maps external port `80` to `8080` |
| **Privilege & Capability Hardening** | `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`, `seccompProfile: RuntimeDefault` | Prevents privilege escalation and restricts kernel syscall surface |
| **Zero-Downtime Rollouts** | `RollingUpdate` (`maxUnavailable: 0`, `maxSurge: 1`) + `readinessProbe` | Unhealthy or unready new pods never receive traffic and never terminate healthy pods |
| **Resource Governance & Autoscaling** | Explicit CPU/Memory `requests` & `limits` + `HorizontalPodAutoscaler` (`minReplicas: 2`, `maxReplicas: 5`) | Prevents noisy-neighbor resource exhaustion and scales automatically under load |
| **Zero-Trust Egress Isolation** | Default-deny egress `NetworkPolicy` allowing only `UDP :53` to CoreDNS | Blocks unauthorized outbound connections, reverse shells, and data exfiltration |

## Directory Structure

```text
06-kubernetes-k3s-production-app/
├── k8s/
│   └── production-stack.yaml   # Namespace, ConfigMap, Deployment, Service, HPA, NetworkPolicy
├── scripts/
│   └── verify.sh               # Automated manifest validation & security control gate
└── README.md
```

## Deployment, Verification & Rollback Workflow

```bash
# 1. Run static manifest & security control verification
./scripts/verify.sh

# 2. Apply stack to a running k3s / Kubernetes cluster
kubectl apply -f k8s/production-stack.yaml
kubectl -n prod-web rollout status deployment/web-app

# 3. Instant rollback if a bad image fails readiness checks
kubectl -n prod-web rollout undo deployment/web-app
```

## Production Focus & Trade-offs

- **Defense-in-depth over convenience:** Running unprivileged Nginx on port `8080` requires explicit Service port translation (`80 -> 8080`), which eliminates root execution without altering client behavior.
- **Strict egress allowlisting:** Restricting outbound traffic to DNS (`UDP :53`) protects stateless web tiers against lateral movement; workloads needing external APIs must declare explicit egress peers.
