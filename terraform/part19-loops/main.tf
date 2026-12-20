terraform {
  required_version = ">= 1.5.0"

  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

provider "local" {}

locals {
  common_prefix = "${var.project_name}-env"
}

resource "local_file" "service_manifest" {
  for_each = var.services

  content  = "Service: ${each.key}\nPort: ${each.value}\nPrefix: ${local.common_prefix}\n"
  filename = "${path.module}/generated/${each.key}.conf"
}
