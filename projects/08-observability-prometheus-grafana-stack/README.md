# Project 08: Observability, Alerting & On-Call Triage Stack

A production-aligned observability configuration providing Prometheus target scraping, symptom-based SLO alerting rules, Grafana datasource provisioning, and a structured on-call incident triage workflow for Kubernetes workloads.

## Observability & Alerting Pipeline

```text
  +-----------------------------------+       +-------------------------------+
  | Kubernetes Workload (prod-web)    |       | cAdvisor & kube-state-metrics |
  | - HTTP /metrics endpoint          |       | - Pod restarts & memory bytes |
  +-----------------------------------+       +-------------------------------+
                   |                                           |
                   +---------------------+---------------------+
                                         |
                                         v (15s Scrape Interval)
                        +---------------------------------+
                        |        Prometheus Server        |
                        |  - prometheus.yml (Scrape Jobs) |
                        |  - alerts.yml (Rule Evaluation) |
                        +---------------------------------+
                                 |               |
                 +---------------+               +---------------+
                 |                                               |
                 v                                               v
  +-----------------------------+                 +-----------------------------+
  |   Grafana Visualization     |                 |   On-Call Alert & Runbook   |
  | - Provisioned Datasource    |                 | - HighPodRestartRate        |
  | - Proxy Access Mode         |                 | - HighContainerMemoryPressure|
  +-----------------------------+                 +-----------------------------+
```

## Configured Alerting Rules & Triage Matrix

| Alert Name | PromQL Condition | For Window | Severity | Immediate Triage Procedure |
| :--- | :--- | :--- | :--- | :--- |
| `HighPodRestartRate` | `increase(kube_pod_container_status_restarts_total{namespace="prod-web"}[15m]) > 2` | `5m` | `warning` | Run `kubectl describe pod` and `kubectl logs --previous` in `prod-web` to check for `CrashLoopBackOff`, probe failures, or exit codes |
| `HighContainerMemoryPressure` | `working_set_bytes / memory_limit_bytes > 0.85` | `5m` | `critical` | Inspect `kubectl top pods`, verify recent deployments for memory leaks, and evaluate memory limit tuning or horizontal scaling |

## Directory Structure

```text
08-observability-prometheus-grafana-stack/
├── prometheus/
│   ├── prometheus.yml   # Global scrape/evaluation intervals & Kubernetes target config
│   └── alerts.yml       # Symptom-driven alert rules with severity & runbook annotations
├── grafana/
│   └── datasource.yml   # Declarative Prometheus datasource provisioning
├── scripts/
│   └── verify.sh        # Automated configuration & alert rule validation
└── README.md
```

## Verification & Triage Commands

```bash
# Validate Prometheus scrape config, alert rules, and Grafana provisioning
./scripts/verify.sh

# Read-only incident triage commands when an alert fires
kubectl -n prod-web get pods -o wide
kubectl -n prod-web top pods
kubectl -n prod-web get events --sort-by=.lastTimestamp
```

## Production Focus & Trade-offs

- **Preventing alert fatigue:** All alert rules include a `5m` `for` duration and actionable `runbook` annotations so transient spikes do not page on-call engineers unnecessarily.
- **Infrastructure-as-Code dashboards:** Grafana datasources are provisioned declaratively (`editable: false`) to prevent manual UI drift across environments.
