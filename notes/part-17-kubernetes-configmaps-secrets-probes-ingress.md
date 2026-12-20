# Part 17: Kubernetes ConfigMaps, Secrets, Probes & Ingress

## Key Concepts
- **ConfigMap & Secret:** Decouple non-sensitive configuration (`ConfigMap`) and sensitive credentials (`Secret`) from container images and Pod specs.
- **Liveness vs. Readiness Probes:** `livenessProbe` restarts unhealthy/stuck containers; `readinessProbe` controls whether a Pod receives traffic from a `Service`.
- **Ingress:** Manages external HTTP/HTTPS routing by host and path into internal Kubernetes `Service` endpoints.

## Manifests & Commands Reviewed
- Declarative `ConfigMap`, `Secret`, `Deployment` (`readinessProbe`, `livenessProbe`, `envFrom`), and `Ingress` manifests.
- Diagnostic workflow: `kubectl describe pod <name>` (to inspect probe failures and events) and `kubectl get ingress`.

## Interview Q&A
1. **How do `livenessProbe` and `readinessProbe` differ in behavior when a check fails?**
   - A failing `livenessProbe` restarts the container; a failing `readinessProbe` removes the Pod from Service load-balancing endpoints without restarting the container.
2. **Is a Kubernetes `Secret` encrypted by default?**
   - No, Secret values are base64-encoded by default; secure production setups require `etcd` encryption at rest, strict RBAC, and external secret management.
3. **Why use `Ingress` instead of separate `LoadBalancer` Services for multiple HTTP apps?**
   - `Ingress` consolidates host- and path-based HTTP/HTTPS routing behind a single entry point, reducing external load balancer overhead.
