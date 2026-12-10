# Part 18: Terraform Basics & Infrastructure as Code (IaC)

## Core Concepts
- **Infrastructure as Code (IaC):** Provisioning and managing infrastructure through declarative configuration files rather than manual console clicks or ad-hoc scripts.
- **Providers:** Plugins that let Terraform interact with APIs and platforms (such as `hashicorp/local`, AWS, Docker, or Kubernetes).
- **State (`terraform.tfstate`):** Maps declared configuration resources to real-world objects and tracks metadata. Never commit state files or secrets to Git.
- **Variables & Outputs:** `variables.tf` parameterizes inputs; `outputs.tf` exposes computed values after apply.

## Core CLI Workflow
- `terraform init`: Initializes the working directory and downloads required providers.
- `terraform plan`: Previews planned additions, modifications, and destructions without changing real resources.
- `terraform apply`: Applies desired state changes to reach the target configuration.
- `terraform destroy`: Removes Terraform-managed resources cleanly.

## Common Interview Questions
1. **Imperative vs. Declarative IaC:** Imperative specifies step-by-step commands to reach a state; declarative defines the desired end state and lets Terraform compute the diff.
2. **Why protect `terraform.tfstate`?** It can store sensitive attributes in plain text and acts as the source of truth for resource tracking; teams typically use remote state with locking (such as S3 + DynamoDB or object storage locking).
3. **Why run `terraform plan` before `terraform apply`?** To review unintended changes or replacements before modifying live infrastructure.
