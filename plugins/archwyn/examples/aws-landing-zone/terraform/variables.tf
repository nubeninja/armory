# EXAMPLE - input variables for the landing zone guardrails stack
variable "home_region" {
  description = "Control Tower home region."
  type        = string
  default     = "eu-west-1"
}

variable "allowed_regions" {
  description = "Regions workloads may use. Global services are exempted in the SCP."
  type        = list(string)
  validation {
    condition     = length(var.allowed_regions) > 0
    error_message = "At least one region must be allowed."
  }
}

variable "security_tooling_account_id" {
  description = "Account ID of the Audit / Security Tooling account (delegated administrator)."
  type        = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.security_tooling_account_id))
    error_message = "Must be a 12-digit AWS account ID."
  }
}

variable "owner" {
  description = "Owning team, used for tagging."
  type        = string
}

variable "cost_center" {
  description = "Cost center for tagging."
  type        = string
}
