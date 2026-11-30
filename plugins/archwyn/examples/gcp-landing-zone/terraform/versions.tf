# EXAMPLE - Google Cloud foundation: folders, org policies, Shared VPC host (Archwyn example)
# Not complete: bootstrap/seed project, logging sinks, SCC, VPC-SC and project factory are
# separate stages (see README; Cloud Foundation Fabric FAST implements them).
# Before use: set variables, run org policies in dry-run/test folder first, verify provider version.
terraform {
  required_version = ">= 1.6.0, < 2.0.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0" # verify the current major version before use
    }
  }
  backend "gcs" {
    # Partial configuration: pass bucket and prefix with -backend-config (bucket in the seed project).
  }
}

provider "google" {
  default_labels = {
    managed-by  = "terraform"
    cost-center = var.cost_center
  }
}
