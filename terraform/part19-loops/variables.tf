variable "project_name" {
  description = "Base project prefix"
  type        = string
  default     = "devops-lab"
}

variable "services" {
  description = "Map of services and their ports"
  type        = map(number)
  default = {
    api    = 8080
    worker = 9000
  }
}
