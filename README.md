# DevOps Lab — Enterprise Cloud-Native & AI Engineering Portfolio

[![DevOps Lab Verification CI](https://github.com/almahamud1234/devops-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/almahamud1234/devops-lab/actions/workflows/ci.yml)

A hands-on portfolio of **14 production-oriented DevOps, Cloud Infrastructure, DevSecOps, and AI Agent projects** built with verification-first engineering practices.

---

## Portfolio Overview

| # | Project | Core Focus |
|---|---|---|
| 01 | `01-production-web-platform` | Reverse proxy, TLS & security headers |
| 02 | `02-terraform-multi-env-infra` | Multi-environment Terraform (`dev`/`prod`) VPC modules |
| 03 | `03-ansible-server-hardening` | Automated Linux server hardening & compliance |
| 04 | `04-microservices-compose-stack` | Multi-service Docker Compose architecture |
| 05 | `05-github-actions-cicd` | Automated CI/CD workflow pipelines |
| 06 | `06-kubernetes-k3s-production-app` | Kubernetes/K3s production workload manifests |
| 07 | `07-python-devops-ai-agent` | Python CLI AI agent for portfolio auditing |
| 08 | `08-observability-prometheus-grafana-stack` | Prometheus metrics & Grafana dashboards |
| 09 | `09-end-to-end-production-service` | Full end-to-end service deployment stack |
| 10 | `10-gitops-helm-platform` | GitOps delivery with Helm charts |
| 11 | `11-terraform-cloud-dr-platform` | Cloud DR, state locking, AES256 & drift checks |
| 12 | `12-devsecops-secrets-supply-chain` | SBOM generation & supply-chain policy checks |
| 13 | `13-ai-document-classification-agent` | AI document classification & routing platform |
| 14 | `14-autonomous-sre-remediation-agent` | Autonomous SRE incident triage & guarded auto-remediation |

---

## Quick Verification

Run the security hygiene check and verify all projects locally:

```bash
# 1. Security hygiene check
./security/check-hygiene.sh

# 2. Verify all projects (01–14)
for script in projects/*/scripts/verify.sh; do
  echo "Running ${script}..."
  bash "${script}"
done

# 3. Run the DevOps AI Agent portfolio audit
PYTHONPATH=projects/07-python-devops-ai-agent python3 -m agent.cli --json
```

Verify a single project:

```bash
bash projects/13-ai-document-classification-agent/scripts/verify.sh
```

---

## Author

- **Name:** Md Abdulla Al Mahamud Rosi
- **Email:** abdullahalmahamudrosi@gmail.com
- **GitHub:** [almahamud1234](https://github.com/almahamud1234)
