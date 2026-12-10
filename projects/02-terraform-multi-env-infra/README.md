# Project 02: Multi-Environment Cloud Infrastructure Blueprint (Terraform)

## 1. Architecture Overview
- **DRY Reusable Module (`modules/app_network_tier/`):** Centralizes `cidrsubnet()` calculation for public/private subnets, High Availability (`enable_ha`) minimum replica enforcement, and ingress port rules.
- **Environment Isolation:** Separate state/variable boundaries for `dev` (`10.10.0.0/16`), `staging` (`10.20.0.0/16`), and `prod` (`10.30.0.0/16`, strict port `443` only).

## 2. System Architecture Diagram
                    [modules/app_network_tier/]
               (cidrsubnet + HA Logic + Firewall Rules)
                 /                |                 \
                v                 v                  v
      [dev: 10.10.0.0/16]  [staging: 10.20.0.0/16]  [prod: 10.30.0.0/16]
      Replicas: 1, HA:off  Replicas: 2, HA:on       Replicas: 3, HA:on
      Ports: 80,443,8080   Ports: 80,443            Ports: 443 only

## 3. Execution Flowchart
[Select Environment (dev / staging / prod)]
      |
      v
[Load environments/<env>/terraform.tfvars]
      |
      v
[Invoke modules/app_network_tier]
      |---> Calculate Public Subnets: cidrsubnet(vpc_cidr, 8, 1..2)
      |---> Calculate Private Subnets: cidrsubnet(vpc_cidr, 8, 10..20)
      |---> Evaluate HA Rule: (enable_ha && count < 2) ? 2 : count
      |
      v
[Output tier_summary & Apply Plan]

## 4. Quick Verification & Run
- Validate all environments: `./scripts/validate-all-envs.sh`
- Plan specific environment: `cd environments/prod && terraform init && terraform plan -var-file=terraform.tfvars`

## 5. Troubleshooting & Interview Notes
- **CIDR Overlap Error:** Ensure each environment uses a non-overlapping `/16` VPC block so future VPC peering works cleanly.
- **Why separate `.tfvars` per environment?** Prevents accidental production changes when testing dev configurations.
