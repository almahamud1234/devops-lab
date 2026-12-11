# CV / Resume Bullet Points & Core DevOps Interview Q&A

## CV / Resume Project Entry
**Cloud-Native DevOps & Platform Engineering Portfolio (`github.com/almahamud1234/devops-lab`)**
- **Production Kubernetes & Zero-Trust Hardening (`k3s`):** Architected and deployed a hardened multi-replica web workload (`nginx-unprivileged`) on `k3s`, enforcing non-root execution (`UID 101`), Linux capability dropping (`ALL`), `readiness`/`liveness` probes, Horizontal Pod Autoscaling (HPA), zero-downtime rolling updates (`maxUnavailable: 0`), and default-deny egress `NetworkPolicy` (`UDP :53` DNS-only).
- **Guardrailed Python DevOps Audit Agent:** Engineered a modular Python CLI diagnostic agent (`unittest`-verified) with strict read-only command allowlisting, automated repository/Kubernetes/observability compliance checks, and Human-in-the-Loop mutation approval gates.
- **Observability, SLO Alerting & Incident Triage:** Configured Prometheus scraping and symptom-based alerting rules (`HighPodRestartRate`, `HighContainerMemoryPressure`) with declarative Grafana datasource provisioning and structured SRE postmortem runbooks.
- **Automated CI Quality Gates & Infrastructure-as-Code:** Built multi-stage GitHub Actions CI pipelines executing automated verification scripts (`verify.sh`), unit tests, and repository secret-hygiene gates across 8 modular projects covering Terraform multi-environment layouts, Ansible Linux hardening, and Docker Compose stacks.

---

## Top 5 Deep-Dive Interview Questions & Answers

### Q1. Zero-Downtime Rollouts & Readiness Probes
**Q:** *How do you ensure zero-downtime deployments in Kubernetes if a newly pushed container image crashes on startup?*
> "In my Kubernetes deployment (`prod-web`), I configured a `RollingUpdate` strategy with `maxUnavailable: 0` and `maxSurge: 1` paired with an HTTP `readinessProbe`. Kubernetes spins up one new pod first, keeps it out of the `Service` load-balancing endpoints until its readiness check passes, and refuses to terminate any healthy existing pods. If the new image fails, the rollout stalls cleanly with zero user impact, and I can immediately run `kubectl rollout undo`."

### Q2. Default-Deny Egress NetworkPolicy Trade-offs
**Q:** *Why did you implement a default-deny egress `NetworkPolicy` allowing only `UDP :53`, and what is the trade-off?*
> "A stateless frontend tier has no business initiating arbitrary outbound connections. Restricting egress solely to CoreDNS (`UDP :53`) prevents reverse shells, command-and-control callbacks, and lateral movement if the container is compromised. The trade-off is operational explicitness—if the service later needs to call an external payment or auth API, we must explicitly whitelist that destination CIDR or namespace selector."

### Q3. Production Memory Pressure Incident Triage
**Q:** *When a `HighContainerMemoryPressure` alert (`> 85%` of memory limit for 5 minutes) fires, what is your exact triage sequence?*
> "I follow a read-only-first triage workflow to avoid destroying diagnostic evidence. First, I run `kubectl -n prod-web top pods` and `kubectl describe pod` to check current RSS/working-set memory and look for previous `OOMKilled` exit codes (`137`). Next, I inspect container logs and correlate the spike with recent deployments or traffic surges to distinguish between an application memory leak and an under-sized memory limit before rolling back or tuning resources."

### Q4. AI Agent Safety Guardrails in Production
**Q:** *How do you prevent an AI-assisted DevOps tool or automation script from accidentally damaging production?*
> "I enforce three boundaries in my Python DevOps Agent: first, code-level allowlisting (`ALLOWED_READONLY_CMDS`) so arbitrary shell execution is impossible; second, cluster-level least-privilege RBAC so the agent's ServiceAccount only holds `get`, `list`, and `watch` permissions; and third, a mandatory Human-in-the-Loop approval gate (`requires_human_approval=True`) before any state-mutating remediation can run."

### Q5. Resource Requests vs. Limits
**Q:** *Why do you separate `requests` and `limits` in Kubernetes container specifications?*
> "`requests` guarantee minimum CPU and memory so the Kubernetes scheduler places the pod on a node with sufficient capacity, and HPA uses CPU requests to calculate target utilization percentages. `limits` act as a hard ceiling—preventing a single misbehaving container from starving neighboring pods on the same node."
