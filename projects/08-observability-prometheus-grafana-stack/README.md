# Project 08: Observability Stack with Prometheus Alerting & Grafana Dashboards

---

## 1. Project Overview

Collecting raw metrics without actionable alert rules or clear visual summaries leaves on-call engineers reacting blind during traffic spikes or upstream failures. Pairing Prometheus alert definitions (`prometheus/alerts.yml`) with structured Grafana dashboards (`grafana/dashboard-overview.json`) makes service health measurable and observable.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| Alert Rules | `prometheus/alerts.yml` | Triggers `HighHttpErrorRate` after sustained `5xx` errors (`> 0.05` over `5m` for `2m`) to avoid single-spike noise. |
| Dashboard Definition | `grafana/dashboard-overview.json` | Standardizes error-rate and p95 latency visualization in version-controlled JSON. |
| Verification Gate | `scripts/verify.sh` | Validates alert rule presence, JSON formatting, and required files. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/08-observability-prometheus-grafana-stack/scripts/verify.sh
```

* **Alert does not fire during synthetic test:** Confirm the metric series `http_requests_total` is scraped by Prometheus and evaluate the expression over a matching window.
* **Dashboard JSON import error:** Run `python3 -m json.tool grafana/dashboard-overview.json` to catch trailing commas or syntax mistakes before importing.
