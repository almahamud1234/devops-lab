# Project 01: Enterprise Production Web Platform & Reverse-Proxy Hardening

---

## 1. Project Overview

A production web platform requires more than serving static pages or forwarding requests to a single container. Without hardened reverse-proxy headers, upstream health tracking, connection pooling, and repeatable smoke verification, edge proxies leak server version metadata or route traffic to degraded backends.

This project structures a production web serving layer with modular Nginx snippets (`nginx/security-headers.conf`, `nginx/upstream.conf`) and automated verification scripts (`scripts/smoke-test.sh`, `scripts/verify.sh`) alongside existing project files.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| Security Headers | `nginx/security-headers.conf` | Disables `server_tokens` and enforces `nosniff`, `SAMEORIGIN`, and `strict-origin-when-cross-origin` to reduce browser-side attack surface. |
| Upstream Pool | `nginx/upstream.conf` | Configures `keepalive 32` and `max_fails=3 fail_timeout=15s` to reuse connections and eject unhealthy upstreams quickly. |
| Smoke & Verify Gate | `scripts/smoke-test.sh`, `scripts/verify.sh` | Validates critical proxy/security invariants before committing or deploying changes. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/01-production-web-platform/scripts/verify.sh
```

* **Upstream 502/504 errors:** Verify backend service ports (`8080`), container health status, and `fail_timeout` thresholds in `nginx/upstream.conf`.
* **Missing security headers on responses:** Confirm `include nginx/security-headers.conf;` is placed in the active `server` / `location` block and reload Nginx.
