# Example engagement: Enterprise Google Cloud foundation

> Acceptance scenario 3: *"Design an enterprise GCP foundation using Organizations, folders, projects, Shared VPC and centralized security."* Fictional client; no prices quoted.

## Executive summary
**Recommendation: an environment-first folder hierarchy with organization policies as guardrails, one Shared VPC host project per environment, centralized logging and Security Command Center at organization level, VPC Service Controls around sensitive data projects, and a Terraform project factory, implemented with Cloud Foundation Fabric FAST stages.** Estimated 6 to 10 weeks for 3 to 4 engineers, assuming Cloud Identity is already synced from the corporate directory.

## Key decisions
| Decision | Recommended | Alternatives | Why |
|---|---|---|---|
| Hierarchy | Folders: common, network, security, production, nonproduction, development | Business-unit first | Policies differ mainly by environment; BUs expressed with labels and sub-folders if needed |
| Foundation code | Cloud Foundation Fabric FAST | terraform-example-foundation; console setup | Modular, maintained, customizable; team is Terraform-proficient |
| Network | Shared VPC per environment; NCC hub when spokes exceed peering comfort | VPC peering mesh | Central network control with app-team project autonomy |
| Exfiltration control | VPC Service Controls on data projects (dry run first) | None | Regulated data in BigQuery and Cloud Storage |
| Workload identity | Workload Identity Federation for CI; SA key creation disabled | SA keys | No long-lived keys |

## Design highlights
- Org policies in [`terraform/main.tf`](terraform/main.tf) (EXAMPLE): disable SA key creation, skip default network, require OS Login, uniform bucket access, public access prevention, domain restricted sharing, resource locations, no VM external IPs.
- Shared VPC hosts per environment with flow logs and Private Google Access; default routes removed so egress is explicit (Cloud NAT or NVA).
- Central logging: aggregated organization sink to log buckets in the logging project (CMEK, retention per policy); Data Access audit logs enabled for sensitive services.
- SCC at organization level; findings exported to the SIEM.
- IAM: groups only, predefined roles, IAM deny policies for guardrails, Privileged Access Manager for elevation (verify GA scope).

Diagram: [`diagrams/foundation-model.yaml`](diagrams/foundation-model.yaml).

## Validation and risks
| Risk / scenario | Mitigation |
|---|---|
| VPC-SC breaks pipelines or support access | Dry-run mode, analyze violations, explicit ingress/egress rules |
| Org policy breaks existing projects | Apply to a test folder first; use policy dry-run where supported |
| Single region | Regional subnets in a second region for DR; regional services (regional MIGs, Cloud SQL HA) |
| Interconnect availability | Follow Google's documented topology for the target SLA |

## Cost (method)
Model in the Google Cloud Pricing Calculator: Cloud Interconnect/HA VPN, Cloud NAT, logging ingestion and retention beyond free allotments, SCC tier, Cloud NGFW tier, KMS keys and operations. All unverified until priced.

## Open questions
1. Is Cloud Identity synced and are groups ready? 2. Data residency locations. 3. SCC tier required. 4. Existing projects to migrate into folders.
