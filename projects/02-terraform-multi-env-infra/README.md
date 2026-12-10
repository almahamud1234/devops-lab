# Project 02: Multi-Environment Cloud Infrastructure Blueprint

Modular Terraform architecture using a shared module (`modules/app_network_tier/`) across `dev`, `staging`, and `prod` environments.

## Environments
- `dev`: CIDR `10.10.0.0/16`, 1 instance, HA disabled, ports `[80, 443, 8080]`
- `staging`: CIDR `10.20.0.0/16`, 2 instances, HA enabled, ports `[80, 443]`
- `prod`: CIDR `10.30.0.0/16`, 3 instances, HA enabled, port `[443]`

## Quick Verify
./scripts/validate-all-envs.sh
