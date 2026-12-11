# Project 10: Multi-Environment Helm Delivery Platform

Single reusable Helm chart (`charts/order-service`) with environment-specific overrides (`values-dev.yaml` vs `values-prod.yaml`) and locked pod security invariants (`maxUnavailable: 0`, `readOnlyRootFilesystem: true`, capability drop `ALL`).

## Verify
./scripts/verify.sh
