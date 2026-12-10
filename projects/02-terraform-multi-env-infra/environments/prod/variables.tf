variable "vpc_cidr" {
  type = string
}

variable "instance_count" {
  type = number
}

variable "enable_ha" {
  type = bool
}

variable "allowed_ports" {
  type = list(number)
}
