# Project 01: Production Web Platform & Hardened Nginx Edge

Production-oriented web edge configuration focusing on clean HTTP routing, security headers, health checks, and repeatable verification.

## Production Focus & Trade-offs
- **Predictable edge behavior:** Explicit upstream/static handling and verification checks prevent silent config drift.
- **Operational readiness:** Designed to pair cleanly with reverse proxies, TLS termination, and container/Kubernetes ingress layers.

## Verification
```bash
./scripts/verify.sh
```
