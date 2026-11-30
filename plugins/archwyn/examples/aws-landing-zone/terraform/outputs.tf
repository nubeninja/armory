# EXAMPLE - outputs consumed by account vending (AFT) and network stacks
output "ou_ids" {
  description = "Top-level OU IDs by key."
  value       = { for k, v in aws_organizations_organizational_unit.top : k => v.id }
}

output "workload_env_ou_ids" {
  description = "Prod and NonProd OU IDs under Workloads."
  value       = { for k, v in aws_organizations_organizational_unit.workloads_env : k => v.id }
}
