# Project 11: Enterprise Modular Terraform Cloud Platform & Automated Drift Detection (EU-Central-1)

An enterprise-grade Infrastructure-as-Code (IaC) architecture designed for **Frankfurt (`eu-central-1`)** workloads with strict **GDPR / DSGVO** data-residency compliance, reusable Terraform modules, remote state locking (`S3 + DynamoDB`), encryption at rest (`AES256`), and exit-code-driven drift detection.

---

## 1. Architectural Problem & Engineering Solution

| Engineering Challenge | Enterprise Solution in This Project |
| :--- | :--- |
| **State Corruption in Teams** | Remote S3 backend paired with a DynamoDB lock table (`terraform-state-locks`) prevents concurrent `terraform apply` race conditions. |
| **Environment Code Duplication** | Parameterized module (`modules/app-stack`) encapsulates VPC networking, versioned audit buckets, and encryption invariants across environments. |
| **Silent Manual Cloud Changes (Drift)** | Automated drift check (`scripts/detect-drift.sh`) executes `terraform plan -detailed-exitcode` (`0` = clean, `2` = drift alert) before deployments. |
| **EU Data Residency & Auditability** | Pinned to `eu-central-1` (Frankfurt) with `GDPR-EU` resource tagging, S3 bucket versioning, and `AES256` server-side encryption. |

---

## 2. Architecture & State-Locking Flow

```text
  [Engineer / CI Pipeline]
           |
           v  (1. Acquire Lease)
  +-------------------------+       +----------------------------+
  | DynamoDB Lock Table     |       | S3 Remote State Bucket     |
  | (terraform-state-locks) |       | (Encrypted AES256 + Ver.)  |
  +-------------------------+       +----------------------------+
           |                                     |
           +------------------+------------------+
                              |
                              v  (2. Reconcile Module)
  +------------------------------------------------------------+
  | AWS eu-central-1 (Frankfurt) - modules/app-stack           |
  |  - Isolated VPC (10.30.0.0/16) + DNS Support               |
  |  - GDPR Audit S3 Bucket (Versioning + SSE-AES256)          |
  +------------------------------------------------------------+
                              |
                              v  (3. Continuous Drift Gate)
  [scripts/detect-drift.sh] -> Exit 0 (Clean) | Exit 2 (Drift!)
```

---

## 3. Repository Layout

```text
projects/11-terraform-cloud-dr-platform/
├── modules/app-stack/
│   ├── versions.tf      # Pinned Terraform >= 1.5.0 & AWS provider ~> 5.0
│   ├── variables.tf     # Typed inputs (environment, vpc_cidr, deletion protection)
│   ├── main.tf          # VPC, GDPR audit bucket, versioning & AES256 encryption
│   └── outputs.tf       # Exported VPC ID & audit bucket identifiers
├── environments/prod/
│   └── main.tf          # eu-central-1 production composition & S3/DynamoDB lock spec
└── scripts/
    ├── detect-drift.sh  # Detailed exit-code drift detector (online & offline checks)
    └── verify.sh        # End-to-end structural & compliance verification gate
```

---

## 4. Operational Runbook & Verification

```bash
# 1. Run full structural, security, and drift-detector verification
./scripts/verify.sh

# 2. Execute drift detection against production environment
./scripts/detect-drift.sh environments/prod

# 3. Standard Terraform workflow (when AWS credentials/LocalStack are active)
terraform -chdir=environments/prod init
terraform -chdir=environments/prod plan -out=tfplan
terraform -chdir=environments/prod apply tfplan
```

---

## 5. Key Production Failure Modes & Mitigations
- **Stale State Lock (`ConditionalCheckFailedException`):** Occurs if a CI runner crashes mid-apply. Inspect the lock ID in DynamoDB and release only after confirming no active process is running (`terraform force-unlock <LOCK_ID>`).
- **Out-of-Band Console Edits:** Handled proactively by running `detect-drift.sh` on a scheduled CI cron before any `apply`.
