# Project 04: Multi-Service Compose Application Stack

Coordinated multi-container application stack modeling service boundaries, environment configuration, and health/startup dependencies.

## Production Focus & Trade-offs
- **Service isolation:** Separates application, reverse-proxy/edge, and supporting services over explicit networks.
- **Local-to-cluster parity:** Mirrors real service-to-service communication patterns before moving workloads to Kubernetes.

## Verification
```bash
./scripts/verify.sh
```
