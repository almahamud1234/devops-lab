terraform {
  required_version = ">= 1.5.0"
}

module "app_stack" {
  source            = "../../modules/app-stack"
  environment       = "staging"
  region            = "eu-central-1"
  vpc_cidr          = "10.20.0.0/16"
  audit_bucket_name = "rosi-gdpr-audit-staging-eu-central-1"
  lock_table_name   = "terraform-state-locks-staging"
}
