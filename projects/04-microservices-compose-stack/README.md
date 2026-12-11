# Project 04: Multi-Container Microservices Stack (Compose, Cache, DB & Healthchecks)

## 1. Overview & Problem Statement
Multi-container systems require ordered startup, network isolation, and persistent storage. This project pairs an **Nginx gateway**, **non-root Python API**, **Redis cache**, and **PostgreSQL database** using healthcheck-gated startup and isolated Docker networks.

## 2. System Architecture & Components
- **Gateway (`gateway` - Nginx):** Exposes port `8080` on `frontend_net` and forwards to `api:8000` once `api` is healthy.
- **API (`api` - Python `appuser`):** Bridges `frontend_net` and `backend_net`; exposes `/health` and `/items/<key>` (`GET`/`POST`).
- **Cache & Database (`cache` - Redis, `db` - PostgreSQL):** Connected to `backend_net` with named volumes (`redis_data`, `pg_data`) and healthchecks (`redis-cli ping`, `pg_isready`).

## 3. System Architecture Diagram
```
[Client :8080] ---> [gateway (Nginx)] ---(frontend_net)---> [api (Python :8000)]
                                                                 |---(backend_net)---> [cache (Redis)]
                                                                 +---(backend_net)---> [db (PostgreSQL)]
```

## 4. Startup & Request Flowchart
```
[compose up -d] ---> [db & cache Healthy] ---> [api Healthy] ---> [gateway Started]
                                                                        |
                                                                        v
                                                              [Client GET/POST /items]
```

## 5. Directory Structure
```
04-microservices-compose-stack/
├── .env.example
├── README.md
├── docker-compose.yml
├── api/
│   ├── Dockerfile
│   └── app.py
├── nginx/nginx.conf
└── scripts/verify.sh
```

## 6. Environment Variables
| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `COMPOSE_PROJECT_NAME` | `microservices_lab` | Compose resource prefix |
| `GATEWAY_PORT` | `8080` | External gateway port |
| `API_PORT` | `8000` | Internal API port |
| `POSTGRES_DB` | `appdb` | Database name |
| `POSTGRES_USER` | `appuser` | Database user |

## 7. Verification & Quickstart
```bash
./scripts/verify.sh
docker compose --env-file .env.example config -q
docker compose --env-file .env.example up --build -d
curl -s http://localhost:8080/health
docker compose --env-file .env.example down -v
```

## 8. Troubleshooting & Interview Notes
- **Network Split:** Keeping `db` and `cache` on `backend_net` avoids exposing storage tiers directly.
- **`service_healthy`:** Ensures dependent services wait until DB and cache pass readiness checks.

## Production Focus & Trade-offs

- **Service isolation:** Separates application, reverse-proxy/edge, and supporting services over explicit networks.
- **Local-to-cluster parity:** Mirrors real service-to-service communication patterns before moving workloads to Kubernetes.
