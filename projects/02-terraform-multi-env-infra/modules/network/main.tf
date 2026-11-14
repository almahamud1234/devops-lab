variable "env_name" { type = string }
variable "cidr_block" { type = string }
variable "subnet_cidrs" { type = list(string) }
output "env_network_summary" {
  value = "${var.env_name}:${var.cidr_block}:subnets=${length(var.subnet_cidrs)}"
}
