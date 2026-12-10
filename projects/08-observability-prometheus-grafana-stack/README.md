# Project 08: Observability, Alerting & On-Call Triage Stack

Production monitoring configuration, SLO-aligned alert rules, Grafana datasource provisioning, and incident triage guidance for Kubernetes workloads.

## Architecture Overview

```text
Workload (prod-web) --> Prometheus Scrape & Rule Engine --> Alert / Triage Runbook
                                     |
                                     +--> Grafana Datasource Provisioning
```

## Included Alerting Rules

| Alert Name | Condition | Severity | Primary Triage Action |
| :--- | :--- | :--- | :--- |
| `HighPodRestartRate` | `> 2` container restarts in `15m` for `5m` | `warning` | Check pod events, OOMKilled reason, and readiness/liveness probes |
| `HighContainerMemoryPressure` | Working set `> 85%` of memory limit for `5m` | `critical` | Verify memory profile, rollout config/limit tuning, and scale safely |

## Verification

```bash
./scripts/verify.sh
```
