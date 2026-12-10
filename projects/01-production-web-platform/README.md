# Project 01: Production-Grade Containerized Web Platform

## Architecture
Client requests arrive at Nginx Reverse Proxy (:8080) and are forwarded over an internal network to a Python API (:8000) running as non-root user `appuser`. The API exposes `/`, `/health`, and `/metrics` for Prometheus scraping, alongside Kubernetes production manifests in `k8s/production-stack.yaml`.

## Diagram
Client (:8080) -> Nginx (nginx/nginx.conf) -> Python API (:8000, app/server.py, non-root appuser) -> /, /health, /metrics -> Prometheus (monitoring/prometheus-capstone.yml)

## Quick Run
docker compose up --build -d
curl http://localhost:8080/health
curl http://localhost:8080/metrics
docker compose down
