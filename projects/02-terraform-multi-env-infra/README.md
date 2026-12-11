# Project 02: Multi-Environment Cloud Infrastructure Blueprint (Terraform)

## 1. Overview & Problem Statement
Copying and pasting Terraform code across `dev`, `staging`, and `prod` causes configuration drift, inconsistent security rules, and accidental changes to production environments. This project implements a DRY (Don't Repeat Yourself) infrastructure blueprint using a single reusable module (`modules/app_network_tier/`) paired with isolated environment directories and `.tfvars` files.

## 2. System Architecture & Component Breakdown
- **Reusable Core Module (`modules/app_network_tier/`):**
  - `main.tf`: Dynamically calculates public and private `/24` subnets from the environment's `/16` CIDR using `cidrsubnet()`, enforces minimum replica counts when `enable_ha` is enabled, and constructs a normalized tier summary.
  - `variables.tf`: Defines typed inputs (`env_name`, `vpc_cidr`, `enable_ha`, `desired_instances`, `allowed_ports`) with clear defaults.
  - `outputs.tf`: Exports computed subnets, effective instance count, and tier configuration summary.
- **Isolated Environments (`environments/{dev,staging,prod}/`):**
  - `dev` (`10.10.0.0/16`): Single-instance setup (`enable_ha = false`), allows ports `[80, 443, 8080]` for fast iteration.
  - `staging` (`10.20.0.0/16`): Multi-instance setup (`enable_ha = true`, `2` instances), allows ports `[80, 443]`.
  - `prod` (`10.30.0.0/16`): High-availability setup (`enable_ha = true`, `3` instances), restricts ingress to port `[443]`.
- **Automated Validation (`scripts/validate-all-envs.sh`):** Runs consistent validation across the module and every environment.

## 3. System Architecture Diagram
```
                  +----------------------------------------------+
                  |          modules/app_network_tier/           |
                  |  cidrsubnet() + HA Minimum Rule + Port Rules |
                  +-------+---------------+--------------+-------+
                          |               |              |
                          v               v              v
            +------------------+ +------------------+ +------------------+
            | dev              | | staging          | | prod             |
            | 10.10.0.0/16     | | 10.20.0.0/16     | | 10.30.0.0/16     |
            | HA: false        | | HA: true (2+)    | | HA: true (2+)    |
            | Ports: 80,443,8080| | Ports: 80, 443   | | Ports: 443 only  |
            +------------------+ +------------------+ +------------------+
```

## 4. Execution Flowchart
```
[Choose Environment: dev | staging | prod]
                    |
                    v
[Load environments/<env>/terraform.tfvars]
                    |
                    v
[Call modules/app_network_tier]
          +---------+---------+
          |                   |
          v                   v
[Compute Public/Private] [Check enable_ha & Replicas]
[Subnets via cidrsubnet] [Enforce Safe Minimum     ]
          +---------+---------+
                    |
                    v
[Review Plan & Apply Safely for Target Env]
```

## 5. Directory Structure
```
02-terraform-multi-env-infra/
├── .env.example
├── README.md
├── modules/
│   └── app_network_tier/
│       ├── main.tf
│       ├── variables.tf
│       └── outputs.tf
├── environments/
│   ├── dev/
│   ├── staging/
│   └── prod/
└── scripts/
    └── validate-all-envs.sh
```

## 6. Environment Configuration Matrix
| Environment | VPC CIDR | HA Enabled | Desired Instances | Allowed Ports |
| :--- | :--- | :--- | :--- | :--- |
| `dev` | `10.10.0.0/16` | `false` | `1` | `80, 443, 8080` |
| `staging` | `10.20.0.0/16` | `true` | `2` | `80, 443` |
| `prod` | `10.30.0.0/16` | `true` | `3` | `443` |

## 7. Verification & Quickstart
```bash
./scripts/validate-all-envs.sh
```

## 8. Troubleshooting & DevOps Interview Notes
- **Overlapping CIDR Blocks:** Assigning distinct `/16` ranges (`10.10.0.0/16`, `10.20.0.0/16`, `10.30.0.0/16`) avoids IP conflicts when peering networks.
- **Blast Radius Isolation:** Separating environment variables and state/config roots prevents a `dev` change from impacting `prod`.
- **Why `cidrsubnet()`?** Dynamically derives subnet CIDRs without hardcoding error-prone IP masks for each tier.

## Production Focus & Trade-offs

- **Environment isolation:** Keeps environment-specific sizing and parameters isolated from shared module logic.
- **State & secret hygiene:** Enforces `.gitignore` protection for state files and local secrets so sensitive artifacts never enter Git.
