module "platform_tier" {
  source         = "../../modules/app_network_tier"
  env_name       = "staging"
  vpc_cidr       = var.vpc_cidr
  instance_count = var.instance_count
  enable_ha      = var.enable_ha
  allowed_ports  = var.allowed_ports
}
