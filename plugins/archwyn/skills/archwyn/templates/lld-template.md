# Low-Level Design: <System / component name>

| Version | Status | Author | Reviewers | Date | Related HLD |
|---|---|---|---|---|---|
| 0.1 | Draft | | | | |

## 1. Scope
Components covered at configuration level.

## 2. Naming and tagging conventions
| Resource type | Pattern | Example |
|---|---|---|
Mandatory tags/labels: owner, cost-center, environment, application, data-classification, managed-by.

## 3. Accounts / subscriptions / projects
| Name | Purpose | Parent (OU/MG/folder) | Environment | Owner |
|---|---|---|---|---|

## 4. Network detail
### 4.1 IP allocation
| Network | CIDR | Region | Environment | Notes |
|---|---|---|---|---|
### 4.2 Subnets
| Subnet | CIDR | AZ/zone | Tier | Route table | NACL/NSG |
|---|---|---|---|---|---|
### 4.3 Routing
Route tables per segment, propagations, static routes, BGP policy.
### 4.4 Security rules
| Rule | Source | Destination | Port/protocol | Purpose |
|---|---|---|---|---|
### 4.5 DNS
Zones, records, resolver endpoints, forwarding rules.
### 4.6 Load balancers and certificates

## 5. Compute
| Workload | Platform | Size/SKU | Min/max | Scaling policy | AZs |
|---|---|---|---|---|---|
Kubernetes detail if applicable: cluster version policy, node pools, add-ons and versions, namespaces, quotas.

## 6. Storage and databases
| Store | Engine/version | Size/class | HA config | Backup/PITR | Encryption key |
|---|---|---|---|---|---|

## 7. Identity and access
| Role / group | Scope | Permissions (policy reference) | Assignment method |
|---|---|---|---|
Workload identities, federation trust conditions, break-glass procedure.

## 8. Encryption and secrets
Key inventory (alias, purpose, rotation, administrators), secrets inventory (name, owner, rotation).

## 9. Logging and monitoring
Log sources and destinations, retention, metrics, alerts (name, condition, severity, route, runbook).

## 10. CI/CD and IaC
Repositories, pipeline stages, environments, approvals, state backends, module versions.

## 11. Backup and DR configuration
Backup plans, schedules, retention, vaults, cross-region copies, DR runbook references.

## 12. Configuration parameters
| Parameter | Dev | Staging | Prod | Notes |
|---|---|---|---|---|

## 13. Sequence and error handling detail

## 14. Test cases for design verification
| ID | Test | Expected result |
|---|---|---|

## 15. Open items
