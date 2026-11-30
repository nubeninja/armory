# EXAMPLE - inputs
variable "org_id" {
  description = "Numeric organization ID."
  type        = string
  validation {
    condition     = can(regex("^[0-9]+$", var.org_id))
    error_message = "org_id must be numeric."
  }
}

variable "allowed_domain_customer_ids" {
  description = "Cloud Identity customer IDs allowed in IAM policies (domain restricted sharing)."
  type        = list(string)
}

variable "allowed_locations" {
  description = "Resource location value groups or locations, for example [\"in:europe-west1-locations\"]."
  type        = list(string)
}

variable "network_host_project_ids" {
  description = "Existing Shared VPC host project IDs keyed by environment (prod, nonprod)."
  type        = map(string)
}

variable "region" {
  description = "Primary region."
  type        = string
  default     = "europe-west1"
}

variable "cost_center" {
  description = "Cost center label."
  type        = string
}
