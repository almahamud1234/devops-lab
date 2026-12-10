output "service_prefix" {
  value = local.service_prefix
}

output "vpc_cidr" {
  value = var.vpc_cidr
}

output "public_subnets" {
  value = local.public_subnets
}

output "private_subnets" {
  value = local.private_subnets
}

output "allowed_ports" {
  value = var.allowed_ports
}

output "effective_replicas" {
  value = local.effective_replicas
}
