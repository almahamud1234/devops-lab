provider "aws" {
  region = "eu-central-1"
}

# Remote State Locking pattern (S3 + DynamoDB)
# backend "s3" {
#   bucket         = "devops-lab-tf-state-eu-central-1"
#   key            = "prod/order-platform/terraform.tfstate"
#   region         = "eu-central-1"
#   dynamodb_table = "terraform-state-locks"
#   encrypt        = true
# }

module "prod_platform" {
  source                     = "../../modules/app-stack"
  environment                = "prod"
  vpc_cidr                   = "10.30.0.0/16"
  enable_deletion_protection = true
}
