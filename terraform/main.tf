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

resource "local_file" "lab_summary" {
  content  = "Environment: ${var.environment}\nOwner: ${var.owner_name}\nManaged by: Terraform\n"
  filename = "${path.module}/generated/lab-info.txt"
}
