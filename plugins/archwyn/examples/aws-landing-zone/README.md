# Example engagement: Enterprise AWS landing zone

> Acceptance scenario 1. Illustrates the output Archwyn should produce for: *"Design an enterprise AWS landing zone using Control Tower, Organizations, centralized networking, Security Hub, GuardDuty and Terraform."* The client is fictional. Prices are not quoted (see Cost).

## 1. Executive summary
Acme Group (fictional, 40 application teams, regulated financial services subsidiary) needs a governed AWS foundation before migrating workloads. **We recommend AWS Control Tower with Account Factory for Terraform (AFT), a Transit Gateway hub with central inspection in a dedicated Network account, delegated security tooling in a Security Tooling account, and SCP/RCP guardrails tested in a Policy Staging OU.** This gives one account per workload per environment, self-service account vending through Git, and organization-wide detection from day one. Foundation delivery is estimated at 8 to 14 weeks with a 4 to 6 person platform team (assumptions in section 9). Decisions required: home region and governed regions, IdP choice for federation, and whether the regulated subsidiary needs a separate organization (we recommend not, see ADR-002).

## 2. Requirements (summary)
| ID | Requirement | Type |
|---|---|---|
| R1 | Account isolation per workload and environment | NFR, security |
| R2 | Central audit logs, immutable for 7 years (assumed retention; confirm with compliance) | Compliance |
| R3 | Workforce SSO via corporate IdP, MFA enforced at IdP | Security |
| R4 | Private hybrid connectivity to two data centers | NFR |
| R5 | Inspection of internet egress and inter-environment traffic | Security |
| R6 | New account in under 1 day, via code review | Operational |
| R7 | All infrastructure as Terraform | Constraint |

Assumptions: eu-west-1 home region, eu-central-1 as second governed region; corporate IdP is Entra ID; ~100 accounts within 2 years. Open questions are listed in section 10.

## 3. Key decisions
| Decision | Recommended | Alternatives | Why |
|---|---|---|---|
| Landing zone tooling | Control Tower + AFT + Terraform customizations | LZA; custom Organizations-only build | Managed baseline + controls library, Git-driven vending; LZA is stronger when broad compliance configs are needed out of the box, but heavier to customize. Revisit if regulators require LZA-aligned baselines. |
| Network hub | Transit Gateway per region, inspection VPC with Network Firewall | Cloud WAN; VPC peering | Two regions do not justify Cloud WAN yet; peering doesn't scale or support central inspection. Revisit at 4+ regions. |
| Egress | Centralized via inspection VPC | NAT per VPC | R5 requires inspection; trade-off is TGW data processing cost (model it). |
| Identity | IAM Identity Center federated to Entra ID with SCIM | IAM users; per-account SAML | No long-lived credentials, central permission sets. |
| Regulated subsidiary | Separate OU with stricter SCPs | Separate organization | One security/ops model; separate org only if regulator requires legal separation. |

ADRs: ADR-001 landing zone tooling, ADR-002 single organization, ADR-003 central egress (use `skills/archwyn/templates/adr-template.md`).

## 4. Architecture
OU structure: Security (Log Archive, Security Tooling), Infrastructure (Network, Shared Services), Workloads (Prod, NonProd), Sandbox, Policy Staging, Suspended. Diagram source: [`diagrams/landing-zone-model.yaml`](diagrams/landing-zone-model.yaml) with generated Mermaid, PlantUML, Structurizr and draw.io files alongside.

```mermaid
flowchart LR
  subgraph corp["Corporate network"]
    idp[/"Corporate IdP"/]
    dc[/"Data center routers"/]
  end
  subgraph org["AWS Organization"]
    subgraph net["Network account"]
      dx["Direct Connect gateway"] -->|"transit association"| tgw["Transit Gateway"]
      tgw -->|"inspect"| fw{{"Network Firewall"}}
      fw -->|"allowed egress"| nat["NAT gateways"]
    end
    subgraph wl["Prod workload account"]
      vpc["Workload VPC (3 AZ)"]
    end
    subgraph sec["Security OU"]
      log[("Log Archive")]
      st["Security Tooling"]
    end
    idc["IAM Identity Center"]
  end
  idp -->|"SAML/SCIM"| idc
  dc -->|"BGP"| dx
  vpc -->|"TGW attachment"| tgw
  vpc -.->|"logs"| log
  vpc -.->|"findings"| st
```

### Network
- IPAM pool 10.64.0.0/12 for AWS eu-west-1 (prod /14, non-prod /14, shared /16), non-overlapping with on-prem ranges (confirm against corporate IPAM).
- TGW route tables: prod, nonprod, shared, inspection. Prod and non-prod cannot route to each other; both reach shared services and on-prem via inspection.
- Direct Connect: two connections in two locations with Site-to-Site VPN backup (AWS high-resiliency model). Maximum resiliency (4 connections) only if tier-1 workloads need it.
- Route 53 Resolver inbound/outbound endpoints in the Network account, rules shared via RAM.

### Security
- Organization CloudTrail and Config to Log Archive with S3 Object Lock; access restricted to security roles.
- Security Hub (CSPM standards: AWS Foundational Security Best Practices, CIS AWS Foundations Benchmark), GuardDuty with relevant protection plans, Inspector, IAM Access Analyzer, Macie for data accounts; all delegated to Security Tooling and auto-enabled for new accounts.
- SCPs: see [`terraform/policies`](terraform/policies). RCPs for data perimeter (`aws:PrincipalOrgID`) are the next increment; test before enforcing.
- Break-glass: two IAM users in the management account with hardware MFA and alarms on use.

## 5. Implementation artifacts
[`terraform/`](terraform/) is labelled **EXAMPLE**: OUs, SCP guardrails and delegated admin. It omits Control Tower enablement (set up via console or the `aws_controltower_landing_zone` resource; verify current support), AFT, network and baseline stacks. `python scripts/validate_artifacts.py examples/aws-landing-zone` reports no errors; run `terraform validate`, `tflint` and `checkov` in CI.

## 6. Validation
| Scenario | Result |
|---|---|
| Account compromised | Blast radius limited to that account; SCPs prevent disabling logging; GuardDuty detects |
| AZ failure | Network Firewall and NAT endpoints per AZ; TGW is regional |
| DX location failure | Second location carries traffic; VPN as last resort |
| SCP mistake | Tested in Policy Staging; Control Tower execution role exempted |
| IdP outage | Break-glass users; document procedure and test twice a year |

## 7. Cost (method, no prices)
Lines to model in the AWS Pricing Calculator for the chosen regions: Control Tower underlying services (Config rules and items, CloudTrail, S3), Security Hub checks and findings, GuardDuty by data volume, Network Firewall endpoints and GB processed, TGW attachments and GB processed, NAT gateways, Direct Connect ports and partner fees, Route 53 Resolver endpoints, KMS keys. Status: **all unit prices unverified**; exclusions: support plan, enterprise discount, staff.

## 8. Roadmap
| Phase | Weeks (range) | Outcome |
|---|---|---|
| Mobilize | 1 to 2 | Team, access, decisions, DX order placed |
| Foundation | 4 to 8 | Control Tower, OUs, SCPs, Identity Center, logging, security tooling |
| Network | 4 to 8 (parallel) | IPAM, TGW, inspection, egress, DNS, VPN then DX |
| Vending | 2 to 4 | AFT pipeline, account baseline, first workload accounts |
| Handover | 1 to 2 | Runbooks, training, operating model |

## 9. Risks
| Risk | L | I | Mitigation |
|---|---|---|---|
| DX lead time | M | H | Order in week 1; VPN for pilot |
| SCP blocks legitimate automation | M | M | Policy Staging OU, exemptions for platform roles |
| Central egress cost growth | M | M | Monitor TGW/NFW processing; revisit distributed egress for non-sensitive VPCs |

## 10. Open questions
1. Confirm governed regions and data residency constraints.
2. Log retention period required by the regulator.
3. Is a separate organization legally required for the subsidiary?
4. Existing on-prem IP ranges and IPAM ownership.
