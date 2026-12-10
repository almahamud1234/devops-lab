# Project 01: Production-Grade Containerized Web Platform

## 1. Architecture Overview
- **Reverse Proxy Layer (Nginx):** Accepts client HTTP traffic on port 8080 and proxies requests over an internal bridge network to the Python API on port 8000.
- **Application Layer (Python API):** Runs inside `python:3.12-slim` as an unprivileged non-root user (`appuser`) with `/`, `/health`, and `/metrics` endpoints and structured JSON logs.
- **Orchestration & Monitoring:** Includes Kubernetes production manifests (`k8s/production-stack.yaml`) with liveness/readiness probes and HorizontalPodAutoscaler (HPA), plus Prometheus scrape config (`monitoring/prometheus-capstone.yml`).

## 2. System Architecture Diagram
[Client :8080] ---> [Nginx Reverse Proxy] ---> [Internal Bridge Net] ---> [Python API :8000 (appuser)]
                                                                               |---> GET /
                                                                               |---> GET /health (K8s Probes)
                                                                               |---> GET /metrics ---> [Prometheus]

## 3. Request & Probe Flowchart
[Start Request]
      |
      v
[Nginx Port 8080] ---> (Invalid Route?) ---> [Return 404/502]
      |
   (Valid)
      v
[Forward to Python API :8000]
      |
      +---> Path == /health  ---> [Return 200 OK JSON] ---> [K8s Liveness/Readiness Pass]
      +---> Path == /metrics ---> [Increment & Export Counter] ---> [Prometheus Scrape]
      +---> Path == /        ---> [Log JSON Access] ---> [Return Service Payload]

## 4. Quick Verification & Run
- Static verification: `./scripts/verify.sh`
- Local Compose run: `docker compose up --build -d` then `curl http://localhost:8080/health`
- Kubernetes deploy: `kubectl apply -f k8s/production-stack.yaml`

## 5. Troubleshooting & Interview Notes
- **502 Bad Gateway on Nginx:** Ensure upstream container name and port (`8000`) match `nginx/nginx.conf` and both containers share the same Docker network.
- **Why non-root (`appuser`)?** Prevents container breakout processes from gaining root privileges on the host kernel.
- **Liveness vs. Readiness Probe:** Liveness restarts a deadlocked container; Readiness stops routing traffic until the app is ready.
