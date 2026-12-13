variable "environment" { type = string }
variable "region" { type = string; default = "eu-central-1" }
variable "vpc_cidr" { type = string; default = "10.30.0.0/16" }
variable "private_subnets" { type = list(string); default = ["10.30.1.0/24", "10.30.2.0/24"] }
variable "public_subnets" { type = list(string); default = ["10.30.101.0/24", "10.30.102.0/24"] }
variable "audit_bucket_name" { type = string }
variable "lock_table_name" { type = string }
variable "compliance_tag" { type = string; default = "GDPR-EU-DSGVO" }
