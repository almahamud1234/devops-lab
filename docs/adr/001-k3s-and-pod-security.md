# ADR-001: Lightweight Kubernetes (`k3s`) & Non-Root Workload Isolation

- **Status:** Accepted
- **Context:** Local and single-node lab environments often suffer from heavy control-plane overhead, while default root containers increase blast radius if compromised.
- **Decision:** Use `k3s` for resource-efficient Kubernetes execution and enforce `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, capability dropping (`ALL`), readiness/liveness probes, HPA, and default-deny egress `NetworkPolicy` (allowing only `UDP :53` DNS).
- **Trade-offs & Consequences:** Requires explicit `emptyDir` mounts for writable runtime paths (`/tmp`, `/var/cache/nginx`, `/var/run`) and unprivileged port mapping (`8080` behind Service port `80`), at the cost of extra manifest clarity and stronger runtime security.
