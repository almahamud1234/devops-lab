# Project 09: End-to-End Production Service & Health/Readiness Baseline

---

## 1. Project Overview

Production services need explicit liveness (`/healthz`) and readiness (`/readyz`) endpoints plus environment metadata so orchestrators and load balancers can route traffic safely without guessing whether a process is alive or ready to serve requests. This project provides a clean reference service (`service/app.py`) with automated verification (`scripts/verify.sh`).

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| Reference HTTP Service | `service/app.py` | Exposes `/healthz`, `/readyz`, and JSON service/environment status using standard library HTTP server for zero external runtime overhead. |
| Verification Gate | `scripts/verify.sh` | Verifies required files and compiles Python source code cleanly before commits advance. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/09-end-to-end-production-service/scripts/verify.sh
```

* **Port already in use on startup:** Set a different `PORT` environment variable (e.g., `PORT=18080 python3 service/app.py`) when running locally alongside other services.
* **Readiness probe fails:** Verify `SERVICE_ENV` and downstream dependencies before admitting traffic to the instance.
