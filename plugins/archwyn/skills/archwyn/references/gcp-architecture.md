# Google Cloud Architecture

Google Cloud specifics: resource hierarchy, foundations, IAM, networking, compute, data, security, operations and AI.

> Version-sensitive: Google Cloud renames products (Cloud Functions is now Cloud Run functions; Anthos capabilities folded into GKE Enterprise and then into GKE; Vertex AI and Gemini branding changes). Check cloud.google.com/docs, release notes and the product's deprecation page before stating features, limits, regions or prices.

## Contents
1. Resource hierarchy
2. Foundation blueprints (Cloud Foundation Fabric, example foundation)
3. IAM and organization policy
4. Networking
5. Compute selection
6. Storage and databases
7. Security services
8. Logging, monitoring and operations
9. Resilience and DR
10. Data and AI
11. IaC on Google Cloud
12. Reference foundation design
13. Common GCP design mistakes

---

## 1. Resource hierarchy

```
Organization (tied to a Cloud Identity or Google Workspace domain)
├── Folders (nest up to 10 levels; keep it shallow)
│   └── Projects (unit of resource ownership, API enablement, quota and billing linkage)
│       └── Resources
```
- IAM policies and Organization Policies inherit down the hierarchy. IAM allow policies are additive; use **IAM deny policies** and **Principal Access Boundary** policies for guardrails (verify current GA status and supported permissions).
- Billing accounts link to projects; one billing account per legal entity is common, with labels and billing export to BigQuery for allocation.
- Typical folder pattern: `bootstrap`, `common` (shared services), `network`, `security`, then environments (`production`, `nonproduction`, `development`) or business units with environments beneath. Group by policy need.

## 2. Foundation blueprints

- **Google Cloud Setup / setup checklist** in the console for small to mid organizations.
- **Enterprise foundations blueprint** (documented architecture) and its Terraform implementation **terraform-example-foundation** (stages: bootstrap, org, environments, networks, projects, app infra).
- **Cloud Foundation Fabric** (open source, Google-maintained): modular Terraform modules plus **FAST** (Fabric FAST) staged landing zone: bootstrap, resource management (hierarchy), security, networking (several topologies), project factory, and optional stages (GKE, data platform). Good when the team is Terraform-proficient and wants an opinionated but customizable foundation.
- **Project factory:** automate project creation with labels, billing, Shared VPC attachment, enabled APIs, IAM groups, budgets.
- **Assured Workloads** for regulated environments (data residency, personnel access controls, compliance regimes); verify which regimes and regions are supported.

## 3. IAM and organization policy

- Identity: Cloud Identity or Workspace users and groups, typically synced from AD/Entra (Google Cloud Directory Sync) or federated via SAML/OIDC; **Workforce Identity Federation** lets an external IdP access Google Cloud without syncing users (check product coverage).
- Grant roles to **groups**, not users; predefined roles over basic roles (Owner/Editor/Viewer are too broad); custom roles where needed. IAM Conditions for time-bound or attribute-based access. Privileged Access Manager (PAM) for just-in-time elevation (verify GA scope).
- **Service accounts** for workloads; disable service account key creation (org policy `iam.disableServiceAccountKeyCreation`); use **Workload Identity Federation** for external workloads (GitHub Actions, GitLab, AWS, Azure) and **Workload Identity Federation for GKE** for pods.
- **Organization Policy constraints** (examples; confirm names in docs): domain restricted sharing (`iam.allowedPolicyMemberDomains`), resource locations (`gcp.resourceLocations`), disable SA key creation, require OS Login, restrict public IPs on VMs (`compute.vmExternalIpAccess`), uniform bucket-level access, restrict VPC peering, skip default network creation (`compute.skipDefaultNetworkCreation`). Custom constraints are available for many services.
- **VPC Service Controls:** service perimeters around projects to mitigate data exfiltration from Google-managed services (BigQuery, Cloud Storage, etc.). Use dry-run mode before enforcing; plan access levels and ingress/egress rules carefully because it breaks undeclared flows.

## 4. Networking

- **VPC networks are global**; subnets are regional. Routes and firewall policies apply network-wide.
- **Shared VPC:** a host project owns the VPC; service projects attach and use subnets. The default enterprise pattern: central network team controls subnets, firewall and connectivity; app teams own workloads. Typically one host project per environment (prod, non-prod).
- **Topologies:**
  - Hub-and-spoke with VPC Network Peering (non-transitive; peering group limits apply) or with **Network Connectivity Center** (NCC) VPC spokes for transitive connectivity at scale.
  - Hub with network virtual appliances using multi-NIC VMs and internal passthrough load balancers as next hops, for centralized inspection.
  - Cloud NGFW (firewall policies: hierarchical at org/folder, global and regional network policies; Enterprise tier adds IPS and TLS inspection).
- **Private access to services:** Private Google Access (subnet-level), **Private Service Connect (PSC)** endpoints for Google APIs and for published services (producer/consumer), private services access for some managed services (Cloud SQL, Memorystore; PSC is increasingly supported).
- **Hybrid:** HA VPN (99.99% SLA when configured per Google's topology requirements), **Cloud Interconnect** (Dedicated or Partner), **Cross-Cloud Interconnect** to other clouds, Cloud Router (BGP). For 99.99% Interconnect availability follow Google's documented topology (connections in two metros, four connections); verify the current requirements.
- **Egress:** Cloud NAT (regional, per Cloud Router); Secure Web Proxy for URL filtering.
- **DNS:** Cloud DNS private zones, forwarding zones, DNS peering, inbound server policies; centralize in the hub/host project.
- **Load balancing:** global external Application Load Balancer (with Cloud CDN and **Cloud Armor** WAF/DDoS), regional ALBs, proxy and passthrough Network Load Balancers, internal load balancers.

## 5. Compute selection

| Need | Prefer | Notes |
|---|---|---|
| Containers without cluster management | **Cloud Run** (services and jobs) | Strong default for HTTP microservices and event-driven containers; scale to zero; Cloud Run functions for function-style code |
| Kubernetes | **GKE Autopilot** (default) or GKE Standard | Autopilot manages nodes and enforces hardening; Standard for node-level control, specific GPU/OS needs; see `kubernetes.md` |
| VMs | Compute Engine (managed instance groups, regional MIGs) | Custom machine types, sole-tenant nodes for licensing; OS Login and IAP TCP forwarding instead of public SSH |
| Batch | Batch, Dataflow (data), GKE jobs | Spot VMs for fault-tolerant work |
| VMware | Google Cloud VMware Engine | Verify licensing changes |
| Legacy PaaS | App Engine | Prefer Cloud Run for new work |
| On-prem/edge | Google Distributed Cloud (connected/air-gapped) | Sovereignty and edge use cases |

## 6. Storage and databases

- **Cloud Storage:** standard, nearline, coldline, archive classes; Autoclass; location types (region, dual-region, multi-region) set durability/availability and cost; uniform bucket-level access; public access prevention; retention policies and Bucket Lock; Object versioning; soft delete.
- Block/file: Persistent Disk and Hyperdisk, Filestore, NetApp Volumes.
- **Relational:** Cloud SQL (MySQL, PostgreSQL, SQL Server; HA regional instances; cross-region replicas), **AlloyDB for PostgreSQL** (high-performance PostgreSQL-compatible), **Spanner** (globally distributed, strongly consistent relational; editions pricing; good for global scale with SQL).
- **NoSQL:** Firestore, Bigtable (wide-column, high throughput), Memorystore (Redis, Valkey, Memcached).
- **Analytics:** **BigQuery** (serverless warehouse, editions vs on-demand pricing, BigLake, BigQuery ML), Dataflow (Apache Beam), Dataproc (Spark/Hadoop), Pub/Sub, Dataplex (governance), Looker. See `data-ai-architecture.md`.

## 7. Security services

| Capability | Service |
|---|---|
| Posture, threats, vulnerabilities | **Security Command Center** (Standard, Premium, Enterprise tiers; Enterprise adds SIEM/SOAR integration with Google SecOps; verify tier features) |
| SIEM/SOAR | Google Security Operations (Chronicle) |
| Keys | **Cloud KMS** (software, Cloud HSM, Cloud EKM for external keys; Autokey for automated CMEK provisioning; verify) |
| Secrets | **Secret Manager** (regional and global secrets, rotation notifications) |
| Exfiltration control | VPC Service Controls |
| Access | Identity-Aware Proxy (IAP), BeyondCorp Enterprise / Chrome Enterprise Premium (check naming) |
| Data protection | Sensitive Data Protection (formerly Cloud DLP) |
| Binary authorization | Binary Authorization for GKE and Cloud Run |
| Audit | Cloud Audit Logs (Admin Activity always on; Data Access logs must be enabled per service) |
| Supply chain | Artifact Registry with vulnerability scanning (Artifact Analysis) |

## 8. Logging, monitoring and operations

- **Cloud Logging:** log buckets, aggregated sinks at organization or folder level to a central logging project (log bucket, BigQuery, Cloud Storage, or Pub/Sub to a SIEM); Log Analytics (SQL over logs); retention and CMEK on log buckets.
- **Cloud Monitoring:** metrics scopes across projects (central monitoring project), uptime checks, alerting, SLO monitoring; Google Cloud Managed Service for Prometheus; Cloud Trace and Cloud Profiler; OpenTelemetry support.
- OS management: VM Manager (OS patch management, inventory, OS policies).
- Active Assist recommenders (rightsizing, idle resources, IAM recommender).

## 9. Resilience and DR

- Zonal, regional and multi-regional resources: know which each service is (for example a zonal persistent disk vs regional PD; regional MIGs; regional GKE clusters; multi-region Cloud Storage, Spanner multi-region configurations).
- Backup and DR Service for VMs and databases; Cloud SQL automated backups and PITR; GKE Backup for GKE.
- DR patterns: cold (backup/restore), warm (replicas), hot (multi-region active). Google's DR planning guide covers these.

## 10. Data and AI

- **Vertex AI:** Model Garden (Google Gemini models and third-party models including Anthropic Claude; check region availability), Vertex AI Studio, Agent Builder / Vertex AI Search, RAG Engine, Vector Search, pipelines, model registry, endpoints, evaluation.
- GPUs and TPUs on Compute Engine and GKE; capacity planning and reservations for accelerators; check regional availability.
- BigQuery for analytics and vector search; AlloyDB AI for in-database vector search.

## 11. IaC on Google Cloud

| Tool | Fit |
|---|---|
| Terraform / OpenTofu (google, google-beta providers) | Primary IaC; Cloud Foundation Fabric and example foundation are Terraform |
| Infrastructure Manager | Managed Terraform execution on Google Cloud |
| Config Connector | Manage GCP resources as Kubernetes CRDs (GitOps-friendly) |
| Deployment Manager | Legacy; avoid for new work (check deprecation status) |

Terraform state in a Cloud Storage bucket (native locking) with versioning, in a dedicated seed/bootstrap project.

## 12. Reference foundation design (summary)

1. Organization with Cloud Identity groups federated to the corporate IdP; super admin accounts protected with security keys and not used day to day.
2. Folders: bootstrap, common, network, security, production, nonproduction, development (or BU-first with env folders below).
3. Org policies: domain restricted sharing, resource locations, disable SA keys, skip default network, restrict external IPs, require OS Login, uniform bucket access.
4. Central logging project with aggregated org sink; central monitoring scope; SCC enabled at org level; Data Access logs for sensitive services.
5. Shared VPC host projects per environment; hub with NCC or peering; Cloud NGFW hierarchical policies; Cloud NAT; Cloud DNS hub; HA VPN and/or Interconnect from the hub.
6. VPC Service Controls perimeters around sensitive data projects (dry run first).
7. Project factory for app teams with labels, budgets, Shared VPC attachment, Workload Identity Federation for CI.
8. KMS keyrings per environment/region; CMEK where required.
Worked version: `examples/gcp-landing-zone/`.

## 13. Common GCP design mistakes

- Basic roles (Editor) granted widely; service account keys downloaded to laptops and CI.
- Default VPC networks left in projects; firewall rules allowing 0.0.0.0/0 to SSH/RDP.
- Enabling VPC Service Controls in enforced mode without dry run, breaking pipelines and support access.
- Peering topologies that hit transitivity or peering-group limits as the estate grows.
- Data Access audit logs not enabled where compliance requires them.
- Assuming a service is regional when it is zonal (single zone failure takes it down).
