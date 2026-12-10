# Project 02: Multi-Environment Cloud Infrastructure Blueprint

## Architecture
A shared Terraform module (`modules/app_network_tier/`) defines dynamic `cidrsubnet` public/private subnets, HA replica rules, and firewall ports, consumed independently by `dev` (10.10.0.0/16), `staging` (10.20.0.0/16), and `prod` (10.30.0.0/16) via separate `.tfvars` files.

## Diagram
modules/app_network_tier -> [dev: 10.10.0.0/16, HA=false] | [staging: 10.20.0.0/16, HA=true] | [prod: 10.30.0.0/16, HA=true, port 443]

## Quick Verify
./scripts/validate-all-envs.sh
