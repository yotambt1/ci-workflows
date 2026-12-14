# Provider-free example so the Terraform workflow can run anywhere.
terraform {
  required_version = ">= 1.7"
}

variable "environment" {
  type    = string
  default = "staging"

  validation {
    condition     = contains(["staging", "prod"], var.environment)
    error_message = "environment must be staging or prod"
  }
}

locals {
  replicas = var.environment == "prod" ? 3 : 1
}

resource "terraform_data" "release" {
  input = {
    environment = var.environment
    replicas    = local.replicas
  }
}

output "replicas" {
  value = local.replicas
}
