output "tier_summary" {
  value = {
    service_prefix     = module.platform_tier.service_prefix
    vpc_cidr           = module.platform_tier.vpc_cidr
    public_subnets     = module.platform_tier.public_subnets
    private_subnets    = module.platform_tier.private_subnets
    allowed_ports      = module.platform_tier.allowed_ports
    effective_replicas = module.platform_tier.effective_replicas
  }
}
