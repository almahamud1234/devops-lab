# Observability Stack with Prometheus & Grafana

> **Module:** `projects/08-observability-prometheus-grafana-stack`  
> **Core Stack:** Prometheus, Grafana, Alertmanager, Scrape Targets & Alerts

## 1. Overview & Problem Statement

Operating reliable services requires deterministic packaging, automated checks, clear telemetry, and safe recovery paths. This module implements `Observability Stack with Prometheus & Grafana` with declarative state, verification gates, and operational runbooks.

## 2. Architecture Diagram

```mermaid
flowchart LR
    Targets["Exporters"] --> Prom["Prometheus"] --> Graf["Grafana"] & Alert["Alertmanager"]
```

## 3. Design Decisions & Trade-offs

* **Declarative & Auditable:** Tracks manifests, values, rules, and scripts in Git for repeatable rollouts and rollbacks.
* **Guardrails & Least Privilege:** Enforces bounded access, clean configuration separation, and security hygiene checks.
* **Trade-off:** Adds structured configuration and verification steps upfront, traded for lower incident risk and faster recovery.

## 4. Verification & Operational Runbook

1. Run `./security/check-hygiene.sh` and validate configurations, manifests, or scripts before applying changes.
2. Confirm service health, metrics/probes, or expected reconciliation output after execution.
3. On failure, inspect logs, recent commits, and health checks, patch the root configuration, and re-verify.

## Author

* **Name:** Md Abdulla Al Mahamud Rosi
* **Email:** abdullahalmahamudrosi@gmail.com
* **GitHub:** [almahamud1234](https://github.com/almahamud1234)
