# Project 01: Production-Grade Containerized Web Platform

## 1. Overview & Problem Statement
Exposing an application server directly to external traffic or running containers as `root` creates security and reliability risks. This project implements a hardened web platform combining an **Nginx reverse proxy**, a **non-root Python HTTP API**, **structured JSON logging**, **Prometheus metrics**, and **Kubernetes autoscaling manifests**.

## 2. System Architecture & Components
- **Nginx Reverse Proxy (`nginx/nginx.conf`):** Listens on port `8080`, forwards client traffic over an internal Docker network to `api:8000`, and sets forwarding headers.
- **Python Web API (`app/server.py`, `app/Dockerfile`):** Runs on `python:3.12-slim` as non-root `appuser` (UID `10001`). Exposes `GET /`, `GET /health`, and `GET /metrics` with JSON access logs.
- **Kubernetes Manifests (`k8s/production-stack.yaml`):** Configures `Namespace`, `ConfigMap`, `Secret`, `Deployment` with HTTP liveness/readiness probes, `ClusterIP` `Service`, and `HorizontalPodAutoscaler` (HPA).
- **Monitoring (`monitoring/prometheus-capstone.yml`):** Configures Prometheus scrape targets and intervals.

## 3. System Architecture Diagram
```
[Client :8080] ---> [Nginx Reverse Proxy] ---> [Docker Bridge Net] ---> [Python API :8000 (appuser)]
                                                                             |---> GET /
                                                                             |---> GET /health (Probes)
                                                                             +---> GET /metrics ---> [Prometheus]
```

## 4. Request & Probe Flowchart
```
[HTTP Request :8080] ---> [Nginx Proxy] ---> (Valid?) --No--> [404/502 Error]
                                |
                               Yes
                                v
                        [Python API :8000]
                          |---> /health  ---> [200 OK JSON]
                          |---> /metrics ---> [Counter Output]
                          +---> /        ---> [JSON Log + Payload]
```

## 5. Directory Structure
```
01-production-web-platform/
├── .env.example
├── README.md
├── docker-compose.yml
├── app/
│   ├── Dockerfile
│   └── server.py
├── nginx/
│   └── nginx.conf
├── k8s/
│   └── production-stack.yaml
├── monitoring/
│   └── prometheus-capstone.yml
└── scripts/
    └── verify.sh
```

## 6. Environment Variables
| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `APP_PORT` | `8000` | Python API listen port |
| `PROXY_PORT` | `8080` | Nginx host port |
| `APP_ENV` | `production` | Environment label |
| `LOG_LEVEL` | `INFO` | Log verbosity |

## 7. Verification & Quickstart
```bash
./scripts/verify.sh
docker compose up --build -d
curl -i http://localhost:8080/health
curl -i http://localhost:8080/metrics
docker compose down
```

## 8. Troubleshooting & Interview Notes
- **502 Bad Gateway:** Verify `api` container is healthy on port `8000` and upstream name in `nginx/nginx.conf` matches the service name.
- **Non-root `appuser`:** Limits privilege escalation if a container process is compromised.
- **Liveness vs. Readiness:** Liveness restarts deadlocked containers; Readiness controls whether traffic routes to a Pod.

## Production Focus & Trade-offs

- **Predictable edge behavior:** Explicit upstream/static handling and verification checks prevent silent config drift.
- **Operational readiness:** Designed to pair cleanly with reverse proxies, TLS termination, and container/Kubernetes ingress layers.
