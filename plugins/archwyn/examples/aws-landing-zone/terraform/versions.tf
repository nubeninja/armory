# EXAMPLE - AWS landing zone guardrails (Archwyn example engagement)
# Purpose: OU structure, SCP guardrails and delegated security administration on top of an
#          existing AWS Control Tower landing zone. Not complete: Control Tower itself, AFT,
#          networking and account baselines are separate stacks (see README).
# Before use: set variables, review every SCP in Policy Staging OU first, verify provider version.
terraform {
  required_version = ">= 1.6.0, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0" # verify the current major version before use
    }
  }
  backend "s3" {
    # Partial configuration: pass bucket/key/region with -backend-config at init time.
    encrypt      = true
    use_lockfile = true # S3 native state locking (Terraform >= 1.10); use dynamodb_table on older versions
  }
}

provider "aws" {
  region = var.home_region
  default_tags {
    tags = {
      managed-by  = "terraform"
      owner       = var.owner
      cost-center = var.cost_center
      stack       = "org-guardrails"
    }
  }
}
