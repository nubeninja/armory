# EXAMPLE - OU structure, SCP guardrails and delegated admin for security services.
# Run from the management account with a role that has Organizations admin rights.
data "aws_organizations_organization" "this" {}

locals {
  root_id = data.aws_organizations_organization.this.roots[0].id
  top_level_ous = {
    security       = "Security"
    infrastructure = "Infrastructure"
    workloads      = "Workloads"
    sandbox        = "Sandbox"
    policy_staging = "Policy Staging"
    suspended      = "Suspended"
  }
}

resource "aws_organizations_organizational_unit" "top" {
  for_each  = local.top_level_ous
  name      = each.value
  parent_id = local.root_id
}

resource "aws_organizations_organizational_unit" "workloads_env" {
  for_each  = toset(["Prod", "NonProd"])
  name      = each.value
  parent_id = aws_organizations_organizational_unit.top["workloads"].id
}

# Baseline guardrails applied to every OU except Policy Staging (test there first).
resource "aws_organizations_policy" "baseline" {
  name        = "baseline-guardrails"
  description = "Deny leaving the org, disabling audit/security services and root usage."
  type        = "SERVICE_CONTROL_POLICY"
  content     = file("${path.module}/policies/scp-baseline.json")
}

resource "aws_organizations_policy" "region_restriction" {
  name        = "region-restriction"
  description = "Deny actions outside approved regions (global services exempted)."
  type        = "SERVICE_CONTROL_POLICY"
  content = templatefile("${path.module}/policies/scp-region.json.tftpl", {
    allowed_regions = jsonencode(var.allowed_regions)
  })
}

resource "aws_organizations_policy" "deny_all" {
  name        = "deny-all-suspended"
  description = "Quarantine for suspended accounts."
  type        = "SERVICE_CONTROL_POLICY"
  content = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Sid = "DenyAll", Effect = "Deny", Action = "*", Resource = "*" }]
  })
}

locals {
  guarded_ous = { for k, v in aws_organizations_organizational_unit.top : k => v.id if !contains(["policy_staging", "suspended"], k) }
}

resource "aws_organizations_policy_attachment" "baseline" {
  for_each  = local.guarded_ous
  policy_id = aws_organizations_policy.baseline.id
  target_id = each.value
}

resource "aws_organizations_policy_attachment" "region" {
  for_each  = local.guarded_ous
  policy_id = aws_organizations_policy.region_restriction.id
  target_id = each.value
}

resource "aws_organizations_policy_attachment" "suspended" {
  policy_id = aws_organizations_policy.deny_all.id
  target_id = aws_organizations_organizational_unit.top["suspended"].id
}

# Delegate security services to the Security Tooling account, not the management account.
resource "aws_guardduty_organization_admin_account" "this" {
  admin_account_id = var.security_tooling_account_id
}

resource "aws_securityhub_organization_admin_account" "this" {
  admin_account_id = var.security_tooling_account_id
}
