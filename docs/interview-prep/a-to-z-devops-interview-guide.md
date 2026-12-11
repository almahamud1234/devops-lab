# A-to-Z DevOps & Cloud Engineering Interview Master Guide

## 1. Linux & System Administration
- **Q1. Troubleshooting High CPU / Load Average:** Check `uptime` and `top`/`htop` to compare load average against `nproc` and distinguish user CPU (`%us`), system (`%sy`), and I/O wait (`%wa`). Use `iostat -xz 1` for disk bottlenecks and `ps -fp <PID>` / `strace -p <PID>` for runaway processes.
- **Q2. Zombie vs. Orphan Process:** A **zombie** (`Z`) has exited, but its parent has not reaped its exit status via `wait()`. An **orphan** is still running after its parent exited and is adopted by `PID 1` (`systemd`).
- **Q3. Listening Ports & Firewall:** Inspect bound sockets via `ss -tulpn | grep :8080` and verify firewall rules via `sudo ufw status verbose`.

## 2. Networking & Security
- **Q4. End-to-End HTTPS Request Flow:** DNS resolution (`A`/`AAAA`) -> TCP 3-way handshake (`SYN`, `SYN-ACK`, `ACK`) on port `443` -> TLS handshake (certificate verification & cipher negotiation) -> HTTP request/response through reverse proxy/ingress to the application.
- **Q5. Connection Refused vs. Connection Timeout:** **Connection refused** means the packet reached the host (`RST`), but nothing is listening on that port. **Connection timeout** indicates packet drops by a firewall/Security Group/`NetworkPolicy` or routing failure.

## 3. Git & Version Control
- **Q6. `git merge` vs. `git rebase`:** Use `rebase` on local feature branches for linear history before PR review; use `merge` for shared branches like `main`, never rewriting shared history.
- **Q7. Reverting a Bad Commit on `main`:** Use `git revert <commit-sha>` to append an inverse commit safely without force-pushing.

## 4. Docker & Container Hardening
- **Q8. Multi-Stage Builds & Hardening:** Separate build dependencies from minimal runtime images, pin image tags, run as non-root (`USER 10001:10001`), never bake secrets into layers, and configure `HEALTHCHECK`.
- **Q9. `ENTRYPOINT` vs. `CMD`:** `ENTRYPOINT` defines the immutable container executable; `CMD` defines default arguments overridable at runtime.

## 5. CI/CD Quality Gates
- **Q10. Zero-Regression CI Pipeline:** Enforce secret hygiene checks -> static syntax/manifest linting -> unit and live HTTP integration tests -> container build verification prior to merge or deployment.

## 6. Infrastructure as Code (Terraform & Ansible)
- **Q11. Remote State Locking & Drift:** Remote state with locking prevents concurrent state corruption across teams; `terraform plan` detects configuration drift between live resources and state.
- **Q12. Ansible Idempotency vs. Terraform Provisioning:** Terraform provisions cloud infrastructure lifecycle; Ansible converges OS/package/service configuration idempotently without duplicating changes.

## 7. Kubernetes (`k3s` & Production Workloads)
- **Q13. Probes & Zero-Downtime Rollouts:** `livenessProbe` restarts deadlocked containers; `readinessProbe` gates `Service` traffic. Pairing `readinessProbe` with `maxUnavailable: 0` and `maxSurge: 1` stalls broken deployments with zero downtime, enabling instant `kubectl rollout undo`.
- **Q14. Pod Termination Lifecycle (`SIGTERM`):** Kubernetes removes the pod IP from `Service` endpoints and sends `SIGTERM`. The app marks `/readyz` unready (`503`) to drain in-flight requests before `terminationGracePeriodSeconds` expires.
- **Q15. `requests` vs. `limits` & `OOMKilled` (`137`):** `requests` guarantee scheduler capacity and drive HPA utilization math; `limits` cap resource consumption—exceeding memory limits triggers kernel `OOMKilled` (`Exit Code 137`).
- **Q16. Default-Deny Egress `NetworkPolicy`:** Restricting egress solely to CoreDNS (`UDP :53`) prevents reverse shells, lateral movement, and unauthorized outbound exfiltration.

## 8. Observability, Prometheus & SRE Triage
- **Q17. Four Golden Signals:** Latency, Traffic, Errors, and Saturation.
- **Q18. Alert `for` Windows:** Adding `for: 5m` suppresses transient noise and prevents on-call alert fatigue.
- **Q19. On-Call Incident Triage Sequence:** Run read-only checks first (`kubectl get pods`, `describe pod`, `logs --previous`, `top pods`, `get events`), mitigate via `kubectl rollout undo` or resource tuning, and document a blameless postmortem.

## 9. Python Automation & Guardrailed AI Ops
- **Q20. Production Guardrails for DevOps Agents:** Enforce strict read-only command allowlists, least-privilege RBAC (`get`, `list`, `watch`), automated `unittest` regression suites, and Human-in-the-Loop approval before state mutations.
