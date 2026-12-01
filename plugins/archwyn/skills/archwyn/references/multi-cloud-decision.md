# Multi-Cloud Decision Engine

How to compare AWS, Azure and GCP, decide between single and multi-cloud, and map equivalent services.

## Contents
1. Decision principles
2. When multi-cloud is justified
3. Multi-cloud patterns and their cost
4. Structured provider comparison method
5. Comparison scorecard template
6. Service equivalence map
7. Portability strategy
8. Output format

---

## 1. Decision principles

- Multi-cloud is not automatically better. It multiplies skills, tooling, security controls, networking, and governance, and it splits commitment discounts. Recommend it only with a clear business or technical justification.
- Compare providers **against the client's requirements**, not in the abstract. "Which cloud is best" has no context-free answer.
- Existing relationships often dominate: enterprise agreements, Microsoft licensing (Azure Hybrid Benefit), existing skills, data gravity, partner ecosystem.
- Separate provider-specific capabilities from portable patterns. Most architecture patterns (hub-spoke, multi-account isolation, IaC, GitOps, zero trust) are portable; the products differ.
- Do not claim one provider is cheaper in general. Cost depends on workload shape, discounts and negotiated terms; model it (`finops.md`).

## 2. When multi-cloud is justified

| Driver | Justification test |
|---|---|
| Regulatory exit or concentration risk | Is a regulator explicitly requiring a tested exit plan or substitutability? (Often satisfied by a documented, tested exit plan rather than running live in two clouds.) |
| Best-of-breed service | Is there a specific service whose capability is materially better and worth the integration cost (for example a data/AI platform)? |
| M&A | Acquired company runs on another cloud; integration cost vs migration cost? |
| Customer requirement | SaaS vendor whose customers demand deployment in their cloud? |
| Geographic coverage | Required region/sovereign cloud only available from one provider? |
| Commercial leverage | Real negotiation benefit that exceeds the duplicated costs? (Rarely quantified honestly.) |

If none applies, recommend a primary cloud with an exit strategy.

## 3. Multi-cloud patterns and their cost

| Pattern | Description | Cost of complexity |
|---|---|---|
| Single cloud + exit plan | One provider, documented and periodically tested exit strategy | Low |
| Workload partitioning ("polycloud") | Each workload on one cloud, chosen per workload | Medium: two foundations, two skill sets, but no cross-cloud runtime coupling |
| SaaS/platform split | Primary IaaS cloud + another cloud's SaaS/data platform | Medium: data movement, egress, identity integration |
| Portable platform (Kubernetes everywhere) | Same app platform across clouds | High: lowest-common-denominator services, platform team, still cloud-specific networking/IAM/data |
| Active-active across clouds | One workload live in two clouds | Very high: data replication and consistency, duplicate everything; justify with extreme availability or regulatory needs |

Common hidden costs: cross-cloud egress, duplicate security tooling, identity federation complexity, split commitment discounts, slower delivery, harder incident response.

## 4. Structured provider comparison method

1. Fix the requirements and weights with the client (business, technical, security, compliance, reliability, performance, operational complexity, team skills, lock-in, cost, integration, migration complexity).
2. For each criterion, define what "good" means for this client.
3. Gather evidence per provider from official docs (regions, compliance attestations, service capabilities). Mark each item Verified/Unverified.
4. Score 1 to 5 with one-line justifications; compute weighted totals.
5. Run a cost model on the same workload definition across providers (`finops.md`), with prices verified from official calculators or pricing APIs; if prices cannot be verified, compare structure (pricing dimensions, discount mechanisms) and give a method rather than numbers.
6. Sensitivity: show whether the winner changes if weights shift (for example cost weight +10%).
7. Recommend, with revisit triggers.

## 5. Comparison scorecard template

| Criterion | Weight | AWS | Azure | GCP | Evidence / notes |
|---|---|---|---|---|---|
| Business requirements fit | | | | | |
| Technical capabilities for the workload | | | | | |
| Security capabilities | | | | | |
| Compliance attestations and residency | | | | | Check each provider's compliance programs page |
| Reliability (regions/zones where needed) | | | | | Check region and zone availability for required regions |
| Performance (latency to users, specialised hardware) | | | | | |
| Operational complexity | | | | | |
| Team skills | | | | | |
| Lock-in / exit cost | | | | | |
| Cost (modelled) | | | | | |
| Integration with existing estate (identity, M365, SAP, data) | | | | | |
| Migration complexity | | | | | |
| **Weighted total** | 100% | | | | |

## 6. Service equivalence map

Equivalence is approximate. Always explain the differences that matter for the workload.

| Category | AWS | Azure | Google Cloud | Notable differences |
|---|---|---|---|---|
| Hierarchy | Organizations, OUs, accounts | Management groups, subscriptions, resource groups | Organization, folders, projects | Policy inheritance and isolation boundary differ |
| Landing zone | Control Tower, LZA | Azure Landing Zones (CAF) | Enterprise foundations blueprint, Cloud Foundation Fabric | |
| Guardrail policy | SCPs, RCPs, Config rules | Azure Policy | Organization Policy, IAM deny | Azure Policy can remediate (DINE/modify) |
| Workforce identity | IAM Identity Center | Entra ID | Cloud Identity / Workforce Identity Federation | Entra ID is also the M365 directory |
| Workload identity | IAM roles | Managed identities | Service accounts | |
| Virtual network | VPC (regional) | VNet (regional) | VPC (global, regional subnets) | GCP VPC spans regions |
| Transit hub | Transit Gateway, Cloud WAN | Virtual WAN, hub-spoke + Azure Firewall, AVNM | Network Connectivity Center, Shared VPC | |
| Private service access | PrivateLink / VPC endpoints | Private Endpoint / Private Link | Private Service Connect | |
| Dedicated connectivity | Direct Connect | ExpressRoute | Cloud Interconnect | |
| VPN | Site-to-Site VPN | VPN Gateway | HA VPN | |
| DNS | Route 53 | Azure DNS, Private Resolver | Cloud DNS | |
| Global L7 LB / CDN | CloudFront + ALB, Global Accelerator | Front Door | Global external ALB + Cloud CDN | |
| WAF | AWS WAF | Azure WAF | Cloud Armor | |
| Firewall service | Network Firewall | Azure Firewall | Cloud NGFW | |
| VMs | EC2 | Virtual Machines | Compute Engine | |
| Managed Kubernetes | EKS | AKS | GKE | GKE Autopilot, EKS Auto Mode, AKS Automatic manage nodes |
| Serverless containers | ECS on Fargate, App Runner | Container Apps | Cloud Run | Cloud Run and Container Apps scale to zero |
| Functions | Lambda | Azure Functions | Cloud Run functions | |
| Object storage | S3 | Blob Storage | Cloud Storage | |
| Block storage | EBS | Managed Disks | Persistent Disk, Hyperdisk | |
| File storage | EFS, FSx | Azure Files, NetApp Files | Filestore, NetApp Volumes | |
| Managed relational | RDS, Aurora | Azure SQL, PostgreSQL/MySQL Flexible Server | Cloud SQL, AlloyDB | |
| Global relational | Aurora Global Database, Aurora DSQL | Azure SQL geo-replication, Cosmos DB for PostgreSQL | Spanner | Spanner offers globally consistent SQL |
| Key-value / document | DynamoDB | Cosmos DB | Firestore, Bigtable | |
| Cache | ElastiCache, MemoryDB | Azure Cache for Redis / Managed Redis | Memorystore | |
| Data warehouse | Redshift | Fabric / Synapse | BigQuery | |
| Streaming | Kinesis, MSK | Event Hubs | Pub/Sub, Managed Kafka | |
| Messaging | SQS, SNS, EventBridge | Service Bus, Event Grid | Pub/Sub, Eventarc | |
| Workflow | Step Functions | Logic Apps, Durable Functions | Workflows | |
| Secrets | Secrets Manager | Key Vault | Secret Manager | |
| Keys | KMS, CloudHSM | Key Vault, Managed HSM | Cloud KMS, Cloud HSM, EKM | |
| Threat detection | GuardDuty | Defender for Cloud | Security Command Center | |
| Posture management | Security Hub (CSPM), Config | Defender CSPM, Azure Policy | Security Command Center | |
| SIEM | Security Lake + partner, OpenSearch | Sentinel | Google SecOps | |
| Audit logs | CloudTrail | Activity Log, Entra audit logs | Cloud Audit Logs | |
| Monitoring | CloudWatch | Azure Monitor | Cloud Monitoring, Cloud Logging | |
| Managed Prometheus / Grafana | AMP, Amazon Managed Grafana | Azure Monitor managed Prometheus, Azure Managed Grafana | Managed Service for Prometheus | |
| IaC native | CloudFormation, CDK | Bicep, ARM | Infrastructure Manager (Terraform) | |
| CI/CD native | CodePipeline, CodeBuild | Azure DevOps, GitHub Actions | Cloud Build, Cloud Deploy | AWS CodeCommit closed to new customers in 2024 (verify) |
| Container registry | ECR | ACR | Artifact Registry | |
| GenAI platform | Bedrock | Azure OpenAI / AI Foundry | Vertex AI | Model catalogues differ by provider and region |
| ML platform | SageMaker AI | Azure Machine Learning | Vertex AI | |
| Backup | AWS Backup | Azure Backup | Backup and DR Service | |
| DR replication | Elastic Disaster Recovery | Site Recovery | Backup and DR, Migrate to VMs | |
| Migration | Application Migration Service, Migration Hub, Transform | Azure Migrate | Migration Center, Migrate to VMs | Check current tool names |
| VMware | VMware Cloud on AWS, Amazon EVS | Azure VMware Solution | Google Cloud VMware Engine | Licensing changed post-Broadcom |
| Hybrid management | SSM, EKS Anywhere/Hybrid Nodes, Outposts | Azure Arc, Azure Local | GKE fleets, Distributed Cloud | |

## 7. Portability strategy

Invest in portability where exit risk is material and cost is low:
- **High value, low cost:** IaC (Terraform/OpenTofu), containers and OCI images, OpenTelemetry, open data formats (Parquet, Iceberg, Delta), standard protocols (OIDC, SAML, S3-compatible APIs where available), Git-based CI/CD, PostgreSQL/MySQL engines.
- **Medium:** Kubernetes as an app platform (portable workloads, but networking, IAM and storage remain provider-specific).
- **Low value / high cost:** abstracting every managed service behind custom interfaces; avoiding all proprietary databases and serverless.
Document an exit plan: data export method and duration, re-platforming effort ranges, contracts, and a periodic test.

## 8. Output format

```
## Recommendation
<Provider or strategy> because <top 2 to 3 requirement-driven reasons>.

## Scorecard
<table from section 5>

## Cost comparison
<structure + verified or placeholder unit prices; method; exclusions>

## Key differences that matter for this workload
<bullets>

## Risks of the recommendation and mitigations

## When to revisit
```
