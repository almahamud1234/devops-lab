# Terraform Multi-Environment Infrastructure

> **Module:** `projects/02-terraform-multi-env-infra`  
> **Core Stack:** Terraform, Modular IaC, Dev/Staging/Prod State Isolation & Drift Prevention

---

## 1. Problem Statement & Engineering Scope

Ad-hoc manual setup across environments leads to configuration drift, inconsistent deployments, and hard-to-debug production incidents. This module establishes a repeatable, version-controlled engineering workflow for `Terraform Multi-Environment Infrastructure` with explicit verification gates and operational runbooks.

---

## 2. Architecture & Design Decisions

* **Declarative & Repeatable Configuration:** Infrastructure, runtime services, and automation workflows are defined as code rather than manual shell steps.
* **Least-Privilege & Safe Defaults:** Restricts exposed ports, isolates internal communication boundaries, and avoids committing secrets or state artifacts.
* **Fast Feedback Verification:** Pairs configuration changes with automated checks so regressions are caught before promotion.

---

## 3. Verification & Operational Runbook

1. Run repository hygiene checks (`./security/check-hygiene.sh`) and module verification scripts if present.
2. Inspect service/configuration status before applying changes and verify health/exit codes after execution.
3. If a check or deployment fails, inspect recent logs/diffs, roll back or fix the root configuration, and re-run verification prior to pushing to `main`.

---

## 4. Interview & Architecture Talking Points

* Explain how `Terraform Multi-Environment Infrastructure` reduces manual toil and prevents environment drift in production.
* Walk through trade-offs between simplicity, security hardening, and operational maintainability.
