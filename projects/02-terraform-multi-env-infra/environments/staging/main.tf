module "platform_tier" {
  source         = "../../modules/app_network_tier"
  env_name       = "staging"
  vpc_cidr       = var.vpc_cidr
  instance_count = var.instance_count
  enable_ha      = var.enable_ha
}

output "tier_summary" {
  value = {
    service_prefix     = module.platform_tier.service_prefix
    vpc_cidr           = module.platform_tier.vpc_cidr
    effective_replicas = module.platform_tier.effective_replicas
  }
}
