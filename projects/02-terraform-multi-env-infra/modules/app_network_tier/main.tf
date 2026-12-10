locals {
  effective_replicas = var.enable_ha && var.instance_count < 2 ? 2 : var.instance_count
  service_prefix     = "${var.env_name}-platform"
  public_subnets     = [cidrsubnet(var.vpc_cidr, 8, 1), cidrsubnet(var.vpc_cidr, 8, 2)]
  private_subnets    = [cidrsubnet(var.vpc_cidr, 8, 10), cidrsubnet(var.vpc_cidr, 8, 20)]
}

resource "null_resource" "tier_blueprint" {
  triggers = {
    service_prefix     = local.service_prefix
    vpc_cidr           = var.vpc_cidr
    public_subnets     = join(",", local.public_subnets)
    private_subnets    = join(",", local.private_subnets)
    allowed_ports      = join(",", [for p in var.allowed_ports : tostring(p)])
    effective_replicas = tostring(local.effective_replicas)
  }
}
