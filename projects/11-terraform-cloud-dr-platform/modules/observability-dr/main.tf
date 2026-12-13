variable "rpo_minutes" { type = number; default = 15 }
variable "rto_minutes" { type = number; default = 30 }
variable "dr_secondary_region" { type = string; default = "eu-central-2" }

output "dr_policy_summary" {
  value = "RPO=${var.rpo_minutes}m,RTO=${var.rto_minutes}m,Secondary=${var.dr_secondary_region}"
}
