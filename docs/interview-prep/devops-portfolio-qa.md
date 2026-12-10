# DevOps Portfolio Architecture & Production Interview Q&A

This guide documents the architectural decisions, trade-offs, security controls, and failure-mode troubleshooting strategies across all five projects in this repository.

---

## Project 01: Production Web Platform (`01-production-web-platform`)

**Q1. Why place an Nginx reverse proxy in front of the Python API instead of exposing the API container directly?**
- **Answer:** Python built-in HTTP servers are not designed for high-concurrency connection buffering, slow-client protection, or edge TLS termination. Nginx handles client buffering, injects security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`), and decouples external traffic routing from backend scaling.

**Q2. What security risk does running the container as `appuser` (non-root) mitigate?**
- **Answer:** Under the Principle of Least Privilege, if an application vulnerability allows Remote Code Execution (RCE), the attacker is restricted to unprivileged user permissions rather than `root` inside the container, significantly reducing container-escape and host-impact risks.

**Q3. How do you troubleshoot an immediate `502 Bad Gateway` right after `docker compose up`?**
- **Answer:** Check `docker ps` to see if the upstream `api` container is still in `(health: starting)` or restarting, inspect `docker logs <api-container>` to confirm it is listening on port `8000`, and verify the Nginx `upstream` service name and port match the Compose service definition.

---

## Project 02: Multi-Environment Terraform Infrastructure (`02-terraform-multi-env-infra`)

**Q4. Why use separate environment directories and state files (`dev`, `staging`, `prod`) instead of Terraform CLI workspaces?**
- **Answer:** CLI workspaces share a single backend configuration, increasing the risk of applying changes to `prod` by mistake. Separate directories and state files isolate blast radius and enforce stricter guardrails (such as minimum HA replica counts) in `prod`.

**Q5. Why calculate subnet CIDRs dynamically with `cidrsubnet()` instead of hardcoding IP blocks?**
- **Answer:** `cidrsubnet()` derives non-overlapping public and private subnets directly from each environment VPC CIDR (`10.10.0.0/16`, `10.20.0.0/16`, `10.30.0.0/16`), preventing human CIDR overlap errors and keeping the module reusable across network sizes.

---

## Project 03: Idempotent Ansible Server Hardening (`03-ansible-server-hardening`)

**Q6. How does this Ansible role guarantee idempotency and prevent broken SSH configurations?**
- **Answer:** Running the playbook twice yields `changed=0` on the second run when state already matches. Pre-flight `assert` checks validate required inputs, Jinja2 templates enforce consistent SSH settings, and handlers reload `sshd` only when configuration files actually change.

---

## Project 04: Multi-Tier Microservices Compose Stack (`04-microservices-compose-stack`)

**Q7. Why isolate `frontend_net` and `backend_net` instead of placing all containers on the default network?**
- **Answer:** Network segmentation prevents the public-facing Nginx `gateway` (`frontend_net`) from directly reaching `db` (PostgreSQL) or `cache` (Redis) on `backend_net`. Only the `api` tier bridges both networks, containing lateral movement if the edge proxy is compromised.

**Q8. Why use `condition: service_healthy` in `depends_on`?**
- **Answer:** Standard `depends_on` only waits for container startup, not database or cache readiness. Healthcheck conditions (`pg_isready`, `redis-cli ping`) ensure `api` starts only after stateful dependencies accept connections.

---

## Project 05: Production CI Quality Gates (`05-github-actions-cicd`)

**Q9. Why enforce `permissions: contents: read` and `concurrency` cancellation in GitHub Actions?**
- **Answer:** `permissions: contents: read` enforces least privilege on `GITHUB_TOKEN` to limit supply-chain blast radius, while `concurrency: cancel-in-progress: true` cancels superseded PR runs to save runner minutes and speed up feedback.
---

## Project 06: Production Kubernetes (`k3s`) Application Stack (`06-kubernetes-k3s-production-app`)

**Q10. Why set `maxUnavailable: 0` and `maxSurge: 1` on a `RollingUpdate` Deployment?**
- **Answer:** Kubernetes creates one new pod (`maxSurge: 1`) and waits for its `readinessProbe` to pass before terminating an existing pod (`maxUnavailable: 0`), preserving full capacity during rolling updates.

**Q11. Why combine `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`, and `automountServiceAccountToken: false`?**
- **Answer:** Together they enforce least privilege and defense in depth: pods cannot run as root, gain escalated privileges, keep Linux capabilities, or expose an unused service account token if compromised.

**Q12. How do `readinessProbe` and `livenessProbe` differ, and why restrict `NetworkPolicy` egress to DNS (`UDP :53`)?**
- **Answer:** `readinessProbe` controls whether a pod receives `Service` traffic, whereas `livenessProbe` triggers a container restart when wedged. Limiting egress to `UDP :53` allows name resolution while blocking unauthorized outbound traffic.

---

## Project 07: Python DevOps Troubleshooting & Audit Agent (`07-python-devops-ai-agent`)

**Q13. How do you keep a DevOps AI agent safe when interacting with repositories and infrastructure?**
- **Answer:** Restrict execution to explicit allowlisted functions/commands, separate read-only diagnostics from state mutations, enforce human-in-the-loop approval before mutating state, and validate logic deterministically in CI.

**Q14. What distinguishes a tool-calling agent from a single-turn LLM prompt?**
- **Answer:** A single-turn LLM prompt relies solely on static model weights, whereas a tool-calling agent inspects live system state through structured tools, evaluates actual outputs, and grounds its diagnosis in real evidence.
---

## Project 08: Observability, Alerting & On-Call Triage Stack (`08-observability-prometheus-grafana-stack`)

**Q15. How do you prevent alert fatigue when configuring Prometheus alerting rules?**
- **Answer:** Alert on symptoms and saturation tied to service health rather than noisy raw counters, use `for` windows to filter transient spikes, and attach clear triage steps to every alert.

**Q16. What is your first step when a pod shows repeated restarts or high memory usage?**
- **Answer:** Inspect pod status, exit codes (such as `OOMKilled`), and recent logs/events first, then verify whether the cause is an application issue, probe misconfiguration, or resource limit mismatch before mutating production state.
