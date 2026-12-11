output "vpc_id" { value = aws_vpc.platform.id }
output "private_subnet_ids" { value = aws_subnet.private[*].id }
output "audit_bucket_arn" { value = aws_s3_bucket.audit_logs.arn }
output "lock_table_name" { value = aws_dynamodb_table.state_locks.name }
