locals {
  effective_replicas = var.enable_ha && var.instance_count < 2 ? 2 : var.instance_count
  service_prefix     = "${var.env_name}-platform"
}

resource "null_resource" "tier_blueprint" {
  triggers = {
    service_prefix     = local.service_prefix
    vpc_cidr           = var.vpc_cidr
    effective_replicas = tostring(local.effective_replicas)
  }
}
