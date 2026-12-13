# Project 02: Multi-Environment Terraform Infrastructure & State Hygiene

---

## 1. Project Overview

Duplicating Terraform configurations across `dev` and `prod` leads to inconsistent CIDR allocations, mismatched resource settings, and accidental production changes. Separating reusable network modules (`modules/network/main.tf`) from environment parameter sets (`envs/dev.tfvars`, `envs/prod.tfvars`) keeps infrastructure predictable and auditable.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| Network Module | `modules/network/main.tf` | Centralizes CIDR and subnet count validation so every environment shares one structural contract. |
| Dev / Prod Profiles | `envs/dev.tfvars`, `envs/prod.tfvars` | Isolates `10.10.0.0/16` (`dev`) from `10.20.0.0/16` (`prod`) with explicit subnet expansion for production redundancy. |
| Verification Gate | `scripts/verify.sh` | Checks module presence, CIDR invariants, and ensures no `.tfstate` files are tracked inside the repo. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/02-terraform-multi-env-infra/scripts/verify.sh
```

* **CIDR overlap between environments:** Assign distinct non-overlapping CIDR blocks per environment (`10.10.0.0/16` vs `10.20.0.0/16`) before peering or transit routing.
* **State file hygiene failure:** Ensure `.tfstate` and `.tfstate.backup` remain ignored in `.gitignore` and stored in remote encrypted backend storage.
