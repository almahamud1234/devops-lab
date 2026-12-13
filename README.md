# DevOps & Cloud Engineering Portfolio Lab (`devops-lab`)

A structured, hands-on portfolio repository of 13 production-inspired infrastructure, containerization, CI/CD, Kubernetes/GitOps, observability, DevSecOps, and progressive delivery projects.

---

## Projects Index (`01`–`13`)

| # | Project | Core Focus |
| :--- | :--- | :--- |
| 01 | `01-production-web-platform` | Reverse proxy hardening, security headers & upstream health/keepalive |
| 02 | `02-terraform-multi-env-infra` | Modular Terraform network layout & `dev`/`prod` environment isolation |
| 03 | `03-ansible-server-hardening` | SSH daemon hardening, host inventory & automated verification |
| 04 | `04-microservices-compose-stack` | Multi-service Docker Compose stack with segmented & internal networks |
| 05 | `05-github-actions-cicd` | CI/CD pipeline with PR/main triggers & security hygiene gates |
| 06 | `06-kubernetes-k3s-production-app` | Kubernetes/K3s Deployment, probes, resource limits & Ingress |
| 07 | `07-python-devops-ai-agent` | Python incident triage helper with structured severity/action output |
| 08 | `08-observability-prometheus-grafana-stack` | Prometheus alert rules & Grafana SLO/observability dashboard JSON |
| 09 | `09-end-to-end-production-service` | Reference HTTP service with `/healthz`, `/readyz` & verification gate |
| 10 | `10-gitops-helm-platform` | Helm chart packaging with base and production replica overrides |
| 11 | `11-terraform-cloud-dr-platform` | Multi-module Terraform (`eu-central-1`), RPO/RTO DR policy & drift checks |
| 12 | `12-devsecops-secrets-supply-chain` | Vault `ExternalSecret`, hardened pod spec, supply-chain policy & SBOM |
| 13 | `13-progressive-delivery-observability-platform` | Weighted canary routing, Prometheus SLO gate & automated rollback controller |

---

## Master Verification & Security Hygiene

```bash
./security/check-hygiene.sh && for d in projects/*; do [ -f "$d/scripts/verify.sh" ] && bash "$d/scripts/verify.sh"; done
```
| 13 | `13-ai-document-classification-agent` | GDPR-aware PII redaction, bilingual document classification & queue routing |
