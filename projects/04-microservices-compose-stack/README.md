# Project 04: Multi-Container Microservices Stack (Compose, Cache, DB & Healthchecks)

## 1. Architecture Overview
- **Gateway Layer (`gateway` - Nginx):** Exposes port `8080` and forwards traffic over `frontend_net` to the `api` service only after `api` passes its healthcheck.
- **Application Layer (`api` - Python 3.12 non-root `appuser`):** Handles `/health` and `/items/<key>` (`GET`/`POST`) requests, bridging `frontend_net` and `backend_net`.
- **Cache & Persistence (`cache` - Redis 7, `db` - PostgreSQL 16):** Attached exclusively to `backend_net` with named volumes (`redis_data`, `pg_data`) and healthchecks (`redis-cli ping`, `pg_isready`).

## 2. System Architecture Diagram
[Client :8080] ---> [gateway: Nginx] ---(frontend_net)---> [api: Python :8000 (appuser)]
                                                                 |---(backend_net)---> [cache: Redis :6379] (redis_data)
                                                                 +---(backend_net)---> [db: PostgreSQL :5432] (pg_data)

## 3. Request & Cache Flowchart
[HTTP Request -> Nginx :8080] ---> [api :8000]
                                       |---> GET /health      ---> [200 OK Health Payload]
                                       |---> POST /items/<k>  ---> [Persist Item] ---> [201 Created]
                                       +---> GET /items/<k>   ---> [Lookup Key] ---> (Found? 200 OK : 404 Not Found)

## 4. Quick Verification & Run
- Static verification: `./scripts/verify.sh`
- Compose config check: `docker compose --env-file .env.example config -q`
- Start stack: `docker compose --env-file .env.example up --build -d`
- Stop & remove volumes: `docker compose down -v`

## 5. Troubleshooting & Interview Notes
- **Why split `frontend_net` and `backend_net`?** Isolates stateful data stores (`db`, `cache`) from ingress/proxy components so external traffic cannot reach storage directly.
- **Why `condition: service_healthy`?** Prevents application containers from failing on startup before PostgreSQL or Redis finishes initializing.
