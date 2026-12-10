variable "env_name" {
  type = string
}

variable "vpc_cidr" {
  type = string
}

variable "instance_count" {
  type    = number
  default = 1
}

variable "enable_ha" {
  type    = bool
  default = false
}

variable "allowed_ports" {
  type    = list(number)
  default = [80, 443]
}
