locals {
  common_tags = {
    Environment = var.environment
    Region      = var.region
    Compliance  = var.compliance_tag
    ManagedBy   = "terraform"
  }
}

resource "aws_vpc" "platform" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  enable_dns_support   = true
  tags = merge(local.common_tags, { Name = "${var.environment}-platform-vpc" })
}

resource "aws_subnet" "private" {
  count             = length(var.private_subnets)
  vpc_id            = aws_vpc.platform.id
  cidr_block        = var.private_subnets[count.index]
  map_public_ip_on_launch = false
  tags = merge(local.common_tags, { Name = "${var.environment}-private-${count.index + 1}" })
}

resource "aws_subnet" "public" {
  count                   = length(var.public_subnets)
  vpc_id                  = aws_vpc.platform.id
  cidr_block              = var.public_subnets[count.index]
  map_public_ip_on_launch = false
  tags = merge(local.common_tags, { Name = "${var.environment}-public-${count.index + 1}" })
}

resource "aws_s3_bucket" "audit_logs" {
  bucket = var.audit_bucket_name
  tags   = merge(local.common_tags, { Name = "${var.environment}-gdpr-audit-logs" })
}

resource "aws_s3_bucket_versioning" "audit_logs" {
  bucket = aws_s3_bucket.audit_logs.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "audit_logs" {
  bucket = aws_s3_bucket.audit_logs.id
  rule {
    apply_server_side_encryption_by_default { sse_algorithm = "AES256" }
  }
}

resource "aws_dynamodb_table" "state_locks" {
  name         = var.lock_table_name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "LockID"
  attribute { name = "LockID"; type = "S" }
  tags = merge(local.common_tags, { Name = "${var.environment}-tf-locks" })
}
