# DevOps & Cloud-Native Production Engineering Portfolio

A structured collection of production-grade DevOps, Infrastructure-as-Code, Configuration Management, Container Orchestration, and CI/CD projects designed with defense-in-depth security, observability, and automated quality gates.

## Portfolio Architecture Overview
```text
+---------------------------------------------------------------------------------+
|                     GitHub Actions CI Quality Gates (Project 05)                |
|  [Gate 1: Secret Hygiene] -> [Gate 2: Shell Lint] -> [Gate 3: Smoke Suites]     |
+----------------------------------------+----------------------------------------+
                                         |
       +----------------+----------------+----------------+----------------+
       v                v                v                v                v
 [Project 01]     [Project 02]     [Project 03]     [Project 04]     [Project 05]
 Web Platform      Terraform       Ansible          Compose Stack    CI/CD Gates
 Nginx+Py+K8s   Multi-Env IaC   SSH Hardening    Nginx+API+DB+Cache GitHub Actions
```

## Projects Matrix
| # | Project | Core Stack | Key Engineering Patterns |
| :--- | :--- | :--- | :--- |
| **01** | [`01-production-web-platform`](projects/01-production-web-platform/README.md) | Docker, Nginx, Python, Kubernetes, Prometheus | Non-root container (`appuser`), reverse proxy, `/health` & `/metrics`, K8s HPA |
| **02** | [`02-terraform-multi-env-infra`](projects/02-terraform-multi-env-infra/README.md) | Terraform, HCL, Bash | DRY reusable module, `cidrsubnet()`, HA replica guardrails, `dev`/`staging`/`prod` isolation |
| **03** | [`03-ansible-server-hardening`](projects/03-ansible-server-hardening/README.md) | Ansible, Jinja2, Linux SSH | Idempotent roles, pre-flight `assert`, Jinja2 SSH hardening, change-driven handlers |
| **04** | [`04-microservices-compose-stack`](projects/04-microservices-compose-stack/README.md) | Docker Compose, Nginx, Python, Redis, PostgreSQL | `frontend_net`/`backend_net` split, `service_healthy` startup order, persistent volumes |
| **05** | [`05-github-actions-cicd`](projects/05-github-actions-cicd/README.md) | GitHub Actions, Bash, Security Hygiene | 4-gate CI pipeline, `permissions: contents: read`, concurrency cancellation, timeouts |

## Repository Structure
```text
devops-lab/
├── .github/workflows/ci.yml                  # Live 4-gate GitHub Actions CI workflow
├── README.md                                 # Portfolio overview & architecture map
├── security/check-hygiene.sh                 # Automated secret & .gitignore hygiene scanner
└── projects/
    ├── 01-production-web-platform/
    ├── 02-terraform-multi-env-infra/
    ├── 03-ansible-server-hardening/
    ├── 04-microservices-compose-stack/
    └── 05-github-actions-cicd/
```

## Quick Verification (Run All Quality Gates Locally)
```bash
./security/check-hygiene.sh
find projects security -name "*.sh" -exec bash -n {} +
for s in projects/*/scripts/verify.sh; do echo "=== $s ==="; "$s"; done
```

## Engineering Standards Applied Across All Projects
- **Least Privilege:** Non-root container users (`appuser`), read-only CI tokens (`contents: read`), and disabled root SSH login.
- **Network Isolation:** Multi-tier Docker networks (`frontend_net` vs. `backend_net`) and non-overlapping VPC CIDRs (`10.10.0.0/16`, `10.20.0.0/16`, `10.30.0.0/16`).
- **Observability & Healthchecks:** Structured JSON logging, Prometheus metrics, Kubernetes probes, and healthcheck-gated service dependencies.

### Additional Production Projects
- `projects/06-kubernetes-k3s-production-app`: Hardened Kubernetes (`k3s`) workload stack with zero-downtime RollingUpdate, non-root Pod security, Traefik Ingress, HPA, and NetworkPolicy.
- `projects/07-python-devops-ai-agent`: Allowlisted Python DevOps diagnostic and Kubernetes security audit agent with human-in-the-loop guardrails.
- `projects/08-observability-prometheus-grafana-stack`: Prometheus scrape/alert rules, Grafana datasource config, and incident triage runbook.

### Architecture Decision Records (ADRs)
- `docs/adr/001-k3s-and-pod-security.md`: Lightweight Kubernetes (`k3s`), non-root container hardening, probes, HPA, and egress `NetworkPolicy` trade-offs.
- `docs/adr/002-ai-agent-guardrails.md`: Allowlisted diagnostics and human-in-the-loop mutation approval in the Python DevOps AI Agent.

### Incident Postmortems & Automated Testing
- `docs/postmortems/01-prod-web-rollout-and-memory-triage.md`: Rollout safety, memory pressure triage workflow, and preventive controls.
- `projects/07-python-devops-ai-agent/tests/test_agent.py`: Unit tests covering repository root discovery, audit checks, and allowlist rejection.
