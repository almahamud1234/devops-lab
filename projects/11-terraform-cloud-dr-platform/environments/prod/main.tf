terraform {
  required_version = ">= 1.5.0"
  backend "s3" {
    bucket         = "rosi-devops-tfstate-eu-central-1"
    key            = "platform/prod/terraform.tfstate"
    region         = "eu-central-1"
    dynamodb_table = "terraform-state-locks"
    encrypt        = true
  }
}

module "app_stack" {
  source            = "../../modules/app-stack"
  environment       = "prod"
  region            = "eu-central-1"
  vpc_cidr          = "10.30.0.0/16"
  audit_bucket_name = "rosi-gdpr-audit-prod-eu-central-1"
  lock_table_name   = "terraform-state-locks"
}

module "dr_policy" {
  source              = "../../modules/observability-dr"
  rpo_minutes         = 15
  rto_minutes         = 30
  dr_secondary_region = "eu-central-2"
}
