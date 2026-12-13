output "vpc_id" {
  value = aws_vpc.main.id
}

output "audit_bucket_name" {
  value = aws_s3_bucket.tf_state_audit.bucket
}
