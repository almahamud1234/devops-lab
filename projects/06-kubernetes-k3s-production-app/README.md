# Kubernetes (k3s) Production Application Stack

> **Module:** `projects/06-kubernetes-k3s-production-app`  
> **Core Stack:** Kubernetes, k3s, Deployments, Services, Ingress, ConfigMaps & Probes

## 1. Problem Statement & Engineering Scope

Operating production workloads requires deterministic packaging, declarative release management, automated health checks, and actionable telemetry. This module implements `Kubernetes (k3s) Production Application Stack` using production-grade defaults and repeatable verification gates.

## 2. Architecture & Design Decisions

* **Declarative State:** All manifests, charts, and scripts are version-controlled in Git for auditability and rollback.
* **Least Privilege:** Enforces non-root execution, scoped network exposure, and strict secret hygiene.
* **Observability & Fast Recovery:** Exposes health probes and telemetry signals so degradation is detected early.

## 3. Verification & Operational Runbook

1. Run `./security/check-hygiene.sh` and module verification scripts before promoting changes.
2. Validate rendered manifests, endpoints, and alert rules against expected health thresholds.
3. On failure, inspect logs and recent commits, patch the declarative definition, and re-verify.
