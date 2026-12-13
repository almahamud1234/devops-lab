variable "environment" {
  type        = string
  description = "Deployment environment (dev, staging, prod)"
}

variable "vpc_cidr" {
  type        = string
  default     = "10.20.0.0/16"
}

variable "enable_deletion_protection" {
  type        = bool
  default     = true
}
