# Project 11: Modular Terraform Cloud Platform & Drift Detection (EU-Central-1)

Production Infrastructure-as-Code architecture designed for Frankfurt (`eu-central-1`) GDPR compliance, featuring reusable Terraform modules, S3 + DynamoDB state locking, server-side encryption (`AES256`), and exit-code-based automated drift detection (`terraform plan -detailed-exitcode`).

## Verify & Drift Check
./scripts/verify.sh
