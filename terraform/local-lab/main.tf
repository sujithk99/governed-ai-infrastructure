
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

provider "local" {}

resource "local_file" "infrastructure_status" {
  filename = "${path.module}/infrastructure_status.txt"

  content = <<-EOT
    GOVERNED AI INFRASTRUCTURE LAB

    Environment: Development
    Platform: Windows
    Automation: Terraform
    Controller: Python

    Status: PROVISIONED
  EOT
}

output "infrastructure_file" {
  value = local_file.infrastructure_status.filename
}

output "infrastructure_status" {
  value = "Infrastructure provisioned successfully"
}
