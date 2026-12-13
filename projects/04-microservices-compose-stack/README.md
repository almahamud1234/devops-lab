# Project 04: Multi-Service Microservices Stack with Network Isolation

---

## 1. Project Overview

Running multi-container applications on a single flat network exposes internal databases, caches, and backend services unnecessarily while lacking health-aware startup dependencies. Separating `frontend-net` from an `internal: true` `backend-net` and wiring service healthchecks creates clean service boundaries in Docker Compose.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| Compose Stack | `compose/docker-compose.yml` | Coordinates `api-gateway`, `orders-service`, and `redis-cache` across segmented networks (`frontend-net` and internal `backend-net`). |
| Healthcheck Gating | `compose/docker-compose.yml` | Ensures `orders-service` passes health probes before `api-gateway` depends on it, reducing cold-start 502s. |
| Verification Gate | `scripts/verify.sh` | Validates required services, internal network isolation, and structure before pushing changes. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/04-microservices-compose-stack/scripts/verify.sh
```

* **Gateway starts before backend is ready:** Keep `depends_on` paired with `condition: service_healthy` rather than container start alone.
* **Internal service cannot reach external internet:** Because `backend-net` sets `internal: true`, route external calls through `api-gateway` or an explicit egress service.
