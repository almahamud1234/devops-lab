# Project 09: End-to-End Production Order Microservice

A complete, production-ready microservice platform combining **Python application engineering**, **live HTTP integration tests**, **hardened non-root containerization**, **Kubernetes (`k3s`) zero-downtime deployment**, and **Prometheus observability**.

## End-to-End System Architecture

```text
  [Client / Traffic] ---> [K8s Service: order-service :80 -> :8000]
                                 |
                                 v
  +------------------------------------------------------------------+
  | Pod: order-service (UID 10001, ReadOnlyRootFS, CapDrop ALL)      |
  |  - GET /healthz   -> Liveness probe                              |
  |  - GET /readyz    -> Readiness probe (drains on SIGTERM)         |
  |  - GET /metrics   -> Prometheus counters & uptime gauges         |
  |  - POST /orders   -> Input validation + structured JSON logs     |
  +------------------------------------------------------------------+
         |                                                |
         v                                                v
  [Prometheus Scraper :15s]                    [Egress NetworkPolicy]
  (monitoring/prometheus-scrape.yaml)          (Default-Deny; UDP :53)
```

## Production Engineering Features

| Layer | Implementation | Operational Benefit |
| :--- | :--- | :--- |
| **Application & Observability** | Native Prometheus `/metrics` endpoint, `/healthz`, `/readyz`, structured JSON logs, and `SIGTERM` graceful drain | Zero-downtime pod termination and real-time request/order telemetry |
| **Container Hardening** | Non-root user (`10001:10001`), `PYTHONDONTWRITEBYTECODE=1`, built-in Docker `HEALTHCHECK` | Minimizes container attack surface and eliminates root execution |
| **Kubernetes Security & Resilience** | `readOnlyRootFilesystem: true`, `capabilities.drop: ["ALL"]`, `maxUnavailable: 0`, HPA (`2-6` replicas), and egress `NetworkPolicy` | Prevents filesystem tampering, enforces zero-downtime rollouts, and blocks unauthorized outbound traffic |
| **Automated Testing** | `tests/test_service.py` spins up a live HTTP server and validates health, order creation, `422` validation errors, and Prometheus metrics | Catches regressions automatically in CI before image build or deployment |

## Directory Structure

```text
09-end-to-end-production-service/
├── app/
│   ├── __init__.py
│   └── main.py                 # Production HTTP service with metrics, probes & SIGTERM drain
├── tests/
│   └── test_service.py         # Live HTTP integration tests
├── k8s/
│   └── deployment.yaml         # Hardened Namespace, Deployment, Service, HPA & NetworkPolicy
├── monitoring/
│   └── prometheus-scrape.yaml  # Prometheus scrape configuration
├── scripts/
│   └── verify.sh               # Automated compilation, live HTTP tests & manifest checks
├── Dockerfile                  # Non-root hardened container definition
└── README.md
```

## Run & Verify Locally

```bash
# Run full compilation, live HTTP integration tests, and K8s/Dockerfile checks
./scripts/verify.sh

# Run the service locally on port 8000
python3 -m app.main
```
