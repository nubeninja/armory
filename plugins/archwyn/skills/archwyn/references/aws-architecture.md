# AWS Architecture

AWS-specific knowledge: landing zones, identity, networking, compute, storage, databases, security, operations and AI. Portable patterns are in `networking.md`, `cloud-security.md` and `kubernetes.md`; this file covers how AWS implements them.

> Version-sensitive: AWS launches and renames services often. Before stating limits, regional availability, feature support or pricing, check the official docs (docs.aws.amazon.com), the AWS What's New feed, and the Regional Services list. Do not quote quota defaults from memory; use Service Quotas.

## Contents
1. Multi-account foundation (Organizations, Control Tower, LZA)
2. Identity and access
3. Networking
4. Compute selection
5. Storage and databases
6. Security services
7. Logging, monitoring and operations
8. Resilience and DR
9. AI and ML (Bedrock, SageMaker)
10. IaC options on AWS
11. Reference landing zone design
12. Common AWS design mistakes

---

## 1. Multi-account foundation

**Why multiple accounts:** the account is AWS's strongest isolation boundary for security, quotas and billing. Follow the AWS whitepaper "Organizing Your AWS Environment Using Multiple Accounts".

- **AWS Organizations:** hierarchy of OUs and accounts, consolidated billing, policy types: Service Control Policies (SCPs, maximum permissions for principals in member accounts), Resource Control Policies (RCPs, maximum permissions on resources, launched late 2024), tag policies, backup policies, AI services opt-out policies, and declarative policies (EC2 baseline configuration). Confirm which policy types and services are supported today. SCPs do not affect the management account; keep workloads out of it.
- **Delegated administrator:** delegate security services (Security Hub, GuardDuty, Config, IAM Access Analyzer, Macie, Inspector, Detective, Firewall Manager) to the Audit/Security Tooling account, not the management account.
- **AWS Control Tower:** managed landing zone setup: creates Log Archive and Audit accounts, Security and Sandbox OUs, configures CloudTrail organization trail and Config, applies controls (preventive via SCPs/RCPs, detective via Config rules, proactive via CloudFormation hooks), and provides Account Factory. Account Factory for Terraform (AFT) adds a GitOps account-vending pipeline. Customizations for Control Tower (CfCT) applies extra CloudFormation/SCPs.
- **Landing Zone Accelerator on AWS (LZA):** an AWS solution that deploys a comprehensive, configuration-driven landing zone (on top of Control Tower where available), with configurations aligned to compliance frameworks (for example for regulated and public sector customers). Good fit when you need broad compliance baselines from configuration files; heavier to operate and customize than plain Control Tower.

### Typical OU structure (adapt to policy needs)
```
Root
├── Security OU          (Log Archive, Audit/Security Tooling)
├── Infrastructure OU    (Network, Shared Services, CI/CD tooling)
├── Workloads OU
│   ├── Prod OU
│   └── NonProd OU        (dev, test, staging accounts)
├── Sandbox OU           (experimentation, budget limits, no connectivity to prod)
├── Policy Staging OU    (test SCP changes before rollout)
├── Suspended OU         (closed or quarantined accounts, deny-all SCP)
└── (Exceptions / Deployments / Transitional as needed)
```
One account per workload per environment is a common default; group small related apps when team ownership is shared.

### Guardrail SCP candidates
Deny leaving the organization; deny disabling CloudTrail, Config, GuardDuty, Security Hub; deny root user actions in member accounts; region restriction (with exemptions for global services); deny creation of IAM users/access keys where Identity Center is the standard; protect the landing zone roles. Test in Policy Staging first. Write SCPs as deny lists with conditions; remember the 5 KB-ish size and attachment limits (verify current values).

## 2. Identity and access

- **IAM Identity Center:** workforce access across accounts. Connect an external IdP (Entra ID, Okta, Ping) via SAML with SCIM provisioning. Use permission sets mapped to groups; avoid IAM users.
- **Roles everywhere:** workloads use IAM roles (EC2 instance profiles, ECS task roles, Lambda execution roles, EKS Pod Identity or IRSA). CI/CD uses OIDC federation (for example GitHub Actions, GitLab) to assume roles; no long-lived access keys.
- **Least privilege:** start from AWS managed policies only for prototyping; generate fine-grained policies with IAM Access Analyzer policy generation from CloudTrail activity. Use permission boundaries to let teams create roles safely.
- **Break-glass:** two or more emergency IAM users or roles in the management account with hardware MFA, monitored by alarms.
- **IAM Access Analyzer:** external access findings, unused access findings, policy validation and custom policy checks in CI.
- **Root user:** MFA, no access keys; centralized root access management for member accounts is available (2024); verify and adopt.

## 3. Networking

- **VPC design:** one VPC per account per region in most cases; subnets per AZ in tiers (public, private-app, private-data, and transit/endpoint subnets). Use **VPC IPAM** to allocate non-overlapping CIDRs from organization pools.
- **Connectivity between VPCs:**
  - **Transit Gateway (TGW):** regional hub, route tables for segmentation (prod, non-prod, shared, inspection), inter-region peering. Default for most enterprises.
  - **AWS Cloud WAN:** global network with segments defined by a policy document, built on TGW-like attachments. Fit for many regions and global WAN replacement.
  - **VPC peering:** simple 1:1, non-transitive; fine for a few VPCs.
  - **VPC Lattice:** application-layer service-to-service connectivity across VPCs and accounts with auth policies; alternative to meshes for service networking.
  - **PrivateLink / VPC endpoints:** private access to AWS services (interface and gateway endpoints for S3 and DynamoDB) and to services exposed by other VPCs.
- **Hybrid:** Site-to-Site VPN (quick, internet-based, two tunnels per connection); **Direct Connect** (dedicated or hosted connections, Direct Connect gateway to reach many VPCs/regions via TGW or VGW). For resilience follow the AWS Direct Connect Resiliency Recommendations (two locations, redundant connections; "maximum resiliency" for critical workloads). Consider VPN over Direct Connect or MACsec for encryption.
- **Egress and inspection:** centralized egress VPC with NAT gateways and **AWS Network Firewall** (or third-party via Gateway Load Balancer) attached to TGW; or distributed NAT per VPC when inspection is not required (trade-off: cost of central data processing vs NAT per VPC; model both).
- **DNS:** Route 53 private hosted zones shared across accounts; Route 53 Resolver inbound/outbound endpoints and forwarding rules shared via AWS RAM for hybrid DNS; Resolver DNS Firewall for egress DNS filtering.
- **Edge:** CloudFront with AWS WAF and Shield (Standard is automatic; Shield Advanced for DDoS response and cost protection), Global Accelerator for static anycast IPs and TCP/UDP acceleration. Elastic Load Balancing: ALB (L7), NLB (L4, static IPs, PrivateLink), GWLB (appliances).
- Share subnets across accounts with **AWS RAM** (VPC sharing) when a central team owns the network but app teams own resources.

## 4. Compute selection

| Need | Prefer | Notes |
|---|---|---|
| Event-driven functions, spiky load | **Lambda** | Check current limits (duration, memory, payload, concurrency) for the workload |
| Containers without managing clusters | **ECS on Fargate** | Simplest container path on AWS; no Kubernetes skills needed |
| Containers with Kubernetes ecosystem needs | **EKS** (consider EKS Auto Mode, Karpenter) | See `kubernetes.md`; justify Kubernetes |
| Web apps with minimal ops | App Runner, Elastic Beanstalk, Amplify Hosting | Check the current status and roadmap of each before recommending |
| Full OS control, legacy, licensing | **EC2** with Auto Scaling groups | Use Graviton (Arm) where software supports it; use Systems Manager instead of SSH bastions |
| Batch/HPC | AWS Batch, ParallelCluster | Spot for fault-tolerant jobs |
| VMware estate | VMware Cloud on AWS or Amazon EVS (Elastic VMware Service) | Licensing and availability changed in 2024 to 2025; verify current offerings (`hybrid-cloud.md`) |
| On-prem/edge AWS | Outposts, Local Zones, Wavelength | Latency or residency driven |

## 5. Storage and databases

- **S3:** default for objects. Block Public Access at account and org level; SSE-S3 is default encryption; use SSE-KMS where key control or audit is required (S3 Bucket Keys to reduce KMS calls); versioning + Object Lock for immutability; lifecycle to Intelligent-Tiering/Glacier classes; access via VPC endpoints and bucket policies with `aws:PrincipalOrgID` and `aws:SourceVpce` conditions.
- **Block/file:** EBS (gp3 default), EFS (NFS), FSx (Windows File Server, NetApp ONTAP, Lustre, OpenZFS).
- **Relational:** RDS (PostgreSQL, MySQL, MariaDB, SQL Server, Oracle, Db2) with Multi-AZ; **Aurora** (MySQL/PostgreSQL-compatible, distributed storage, Global Database for cross-region DR, Serverless v2 for variable load). Consider Aurora DSQL for distributed SQL (newer; verify GA regions and features).
- **NoSQL:** DynamoDB (on-demand vs provisioned capacity, global tables for multi-region active-active, PITR); ElastiCache / MemoryDB (Redis OSS / Valkey compatible); DocumentDB; Keyspaces; Neptune; Timestream.
- **Analytics:** Redshift, Athena, Glue, EMR, Lake Formation, OpenSearch Service, Kinesis, MSK. See `data-ai-architecture.md`.

## 6. Security services

| Capability | Service |
|---|---|
| Threat detection | GuardDuty (incl. protection plans for S3, EKS, runtime, RDS, Lambda, malware) |
| Posture and findings aggregation | Security Hub (CSPM controls such as AWS Foundational Security Best Practices and CIS AWS Foundations; AWS expanded Security Hub in 2025 and renamed the posture part Security Hub CSPM; verify current naming and features) |
| Configuration compliance | AWS Config rules and conformance packs, organization aggregator |
| Vulnerability scanning | Amazon Inspector (EC2, ECR images, Lambda) |
| Sensitive data discovery | Macie |
| Investigation | Detective |
| Keys | KMS (customer managed keys, key policies, multi-region keys), CloudHSM for dedicated HSM |
| Secrets | Secrets Manager (rotation), Systems Manager Parameter Store for configuration |
| Certificates | ACM, AWS Private CA |
| Network protection | Network Firewall, WAF, Shield, Firewall Manager (central policy) |
| Audit | CloudTrail organization trail to Log Archive with S3 Object Lock; CloudTrail Lake for querying |
| Access analysis | IAM Access Analyzer |
| Data perimeter | SCPs + RCPs + VPC endpoint policies using `aws:PrincipalOrgID`, `aws:ResourceOrgID`, `aws:SourceVpc` (see AWS data perimeter guidance) |
| Security data lake | Amazon Security Lake (OCSF format) |

## 7. Logging, monitoring and operations

- **CloudWatch:** metrics, logs, alarms, dashboards, Container Insights, Application Signals (APM), Synthetics, RUM, cross-account observability with a monitoring account. Amazon Managed Service for Prometheus and Amazon Managed Grafana for Prometheus-native stacks; AWS Distro for OpenTelemetry (ADOT) for OTel collection. X-Ray for tracing (OTel-based paths are now preferred; check current guidance).
- **Systems Manager:** Session Manager (no SSH/bastion, logged sessions), Patch Manager, State Manager, Automation runbooks, Inventory, Parameter Store, Incident Manager (check current status).
- **AWS Health and Trusted Advisor** for service events and checks; **Compute Optimizer** for rightsizing.
- Central log architecture: CloudTrail + Config + VPC Flow Logs + service logs to the Log Archive account; security analytics via Security Lake or SIEM.

## 8. Resilience and DR

- Multi-AZ is the default for production. Regions are independent; multi-region adds cost and complexity, so justify with RTO/RPO or regulatory needs.
- DR strategies (AWS terminology): backup and restore, pilot light, warm standby, multi-site active/active; RTO/RPO decrease and cost increases in that order.
- **AWS Backup** with organization backup policies, cross-account and cross-region copies, vault lock for immutability; logically air-gapped vaults where available.
- **AWS Elastic Disaster Recovery (DRS)** for block-level replication of servers to AWS.
- **Route 53 Application Recovery Controller** for readiness checks and routing controls; Route 53 health checks and failover routing.
- **Resilience Hub** for assessing RTO/RPO against app definitions; **Fault Injection Service (FIS)** for chaos experiments.

## 9. AI and ML

- **Amazon Bedrock:** managed access to foundation models from Anthropic, Amazon, Meta, Mistral and others (model availability varies by region; verify). Features include Knowledge Bases (managed RAG), Agents, Guardrails, model evaluation, provisioned throughput, and cross-region inference. Access privately via VPC endpoints; control model access with IAM and SCPs.
- **SageMaker AI:** training, hosting, pipelines, model registry; the newer SageMaker Unified Studio combines data and AI tooling (verify naming).
- GPU compute: EC2 accelerated instance families, EKS with GPU node pools, capacity blocks for reserved GPU windows; check regional capacity.
- See `data-ai-architecture.md` for RAG and LLMOps patterns.

## 10. IaC options on AWS

| Tool | Fit |
|---|---|
| Terraform / OpenTofu (AWS provider) | Multi-cloud teams, large module ecosystem (for example terraform-aws-modules), AFT |
| CloudFormation | Native, StackSets for multi-account, used by Control Tower/CfCT/LZA |
| AWS CDK | Developers preferring TypeScript/Python, synthesizes to CloudFormation |
| AWS SAM | Serverless apps |

Pin provider versions; store Terraform state in S3 with locking (S3 native locking via `use_lockfile` is available in recent Terraform versions; DynamoDB locking is the older approach, verify for the version in use) and encryption, in a dedicated account.

## 11. Reference landing zone design (summary)

1. Control Tower in the home region with governed regions limited to those approved; Log Archive and Audit accounts; Organization CloudTrail.
2. OUs as in section 1; SCP guardrails; RCPs for data perimeter.
3. IAM Identity Center federated to the corporate IdP with SCIM; permission sets per role (Admin break-glass, Platform, Developer, ReadOnly, Security Audit).
4. Network account: TGW per region, IPAM pools, inspection VPC with Network Firewall, centralized egress, Route 53 Resolver endpoints, Direct Connect gateway with redundant connections and VPN backup.
5. Security Tooling account: delegated admin for Security Hub, GuardDuty, Config aggregator, Inspector, Macie, Access Analyzer, Detective, Firewall Manager.
6. Shared Services: CI/CD runners, artifact repositories, directory services if needed.
7. Account vending via AFT or Control Tower Account Factory with baseline customizations (VPC from IPAM, budget alarms, tags, IAM roles).
8. Backup policies, tag policies, cost allocation tags, budgets per account.
Worked version: `examples/aws-landing-zone/`.

## 12. Common AWS design mistakes

- Workloads in the management account.
- IAM users and long-lived access keys for people or CI.
- One giant shared VPC for everything without segmentation, or overlapping CIDRs that block future connectivity.
- NAT gateway per AZ in dozens of VPCs without comparing to centralized egress (or the reverse: centralizing when no inspection is required, adding TGW data processing cost).
- Security services enabled in some accounts and regions only; not enabled in new accounts by default.
- No tested restores; backups in the same account with the same credentials as production.
- Assuming a service or instance type is available in every region.
- Single Direct Connect connection treated as resilient.
