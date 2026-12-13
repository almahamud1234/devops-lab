# Project 11: Enterprise Modular Terraform Cloud Platform, DR & Drift Detection (EU-Central-1)

## Problem Statement

Provisioning and maintaining cloud infrastructure across environments by hand or with monolithic Terraform scripts creates severe operational risk in production. When staging and production configurations drift apart, when two engineers or CI pipelines run concurrent state updates without locking, or when audit logs lack encryption and EU data residency guarantees (**GDPR / DSGVO** in Germany), deployments become slow, error-prone, and non-compliant.

This project models an enterprise Infrastructure-as-Code (IaC) platform anchored in **`eu-central-1` (Frankfurt)** with reusable Terraform modules (`app-stack` and `observability-dr`), isolated `staging` and `prod` environment compositions, remote state locking (`S3 + DynamoDB`), server-side encryption (`AES256`), defined DR recovery objectives (`RPO`/`RTO`), and automated drift detection.

---

## Architecture & Engineering Design

The platform separates **reusable infrastructure modules** from **environment-specific compositions** so networking, auditing, and DR baselines stay consistent while blast radius remains isolated between environments.

| Component | Responsibility | Enterprise Rationale |
| :--- | :--- | :--- |
| `modules/app-stack` | Provisions VPC, private/public subnets (`map_public_ip_on_launch = false`), versioned GDPR audit S3 bucket with `AES256` encryption, and DynamoDB state lock table. | Enforces private-by-default subnet posture, audit trail immutability/versioning, and consistent tagging across environments. |
| `modules/observability-dr` | Encodes target RPO (`15m`), RTO (`30m`), and secondary EU region (`eu-central-2`) parameters for disaster recovery planning. | Makes resilience targets explicit as code instead of leaving DR assumptions undocumented. |
| `environments/prod/main.tf` | Wires `app_stack` and `dr_policy` for `prod` in `eu-central-1` with S3 backend state and `terraform-state-locks` DynamoDB locking. | Prevents concurrent state corruption and keeps production data inside EU boundaries. |
| `environments/staging/main.tf` | Provides an isolated pre-production composition (`10.20.0.0/16`) for validating changes before `prod` rollout. | Catches module or variable regressions before touching production infrastructure. |
| `scripts/detect-drift.sh` | Runs `terraform plan -detailed-exitcode` in online mode (`DRIFT_ONLINE=1`) or validates state locking, `AES256`, and `eu-central-1` invariants locally/offline. | Detects out-of-band console/API changes early and keeps local verification deterministic. |

---

## Project Structure

* `modules/app-stack/versions.tf` — Terraform and AWS provider version constraints
* `modules/app-stack/variables.tf` — Typed input variables for CIDRs, buckets, lock tables, and GDPR tags
* `modules/app-stack/main.tf` — VPC, private/public subnets, versioned AES256 audit bucket, and state lock table
* `modules/app-stack/outputs.tf` — Exported VPC ID, subnet IDs, audit bucket ARN, and lock table name
* `modules/observability-dr/main.tf` — RPO, RTO, and secondary DR region policy module
* `environments/prod/main.tf` — Production `eu-central-1` composition with remote S3 + DynamoDB state locking
* `environments/staging/main.tf` — Staging environment composition with isolated CIDR block
* `scripts/detect-drift.sh` — Drift detection and compliance invariant script
* `scripts/verify.sh` — Full repository, state-hygiene, and drift-check verification gate

---

## Operational Runbook

```bash
./scripts/verify.sh
./scripts/detect-drift.sh environments/prod
DRIFT_ONLINE=1 ./scripts/detect-drift.sh environments/prod
```

---

## Troubleshooting & Failure Modes

* **State lock stuck after an interrupted `terraform apply`:** Verify no active pipeline or engineer session is running, inspect the lock item in `terraform-state-locks`, and recover using `terraform force-unlock <LOCK_ID>`.
* **Drift exit code `2` reported in CI:** Out-of-band changes occurred in the cloud environment; review the `terraform plan` diff, decide whether to codify the change into Git or revert the manual change, and re-apply cleanly.
* **State or `.terraform` artifacts accidentally created locally:** Never commit `.tfstate` or `.terraform/` directories; rely on `.gitignore` and remote encrypted state storage.
