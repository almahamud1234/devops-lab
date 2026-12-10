# Project 01: Production-Grade Containerized Web Platform

Production-ready containerized web service with Nginx reverse proxy, non-root Python API, JSON logs, Prometheus metrics, and Kubernetes manifests.

## Endpoints and Components
- Nginx Reverse Proxy on port 8080 forwarding traffic to Python API on port 8000
- Non-root container user (appuser) inside python:3.12-slim
- Routes: / (service metadata), /health (health probe), /metrics (Prometheus counter)
- Kubernetes manifests in k8s/production-stack.yaml (Namespace, ConfigMap, Secret, Deployment, Service, HPA)

## Quick Run
docker compose up --build -d
curl http://localhost:8080/
curl http://localhost:8080/health
curl http://localhost:8080/metrics
docker compose down
