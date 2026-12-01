# Azure Architecture

Azure-specific knowledge: Azure Landing Zones, identity, governance, networking, compute, data, security, operations and AI.

> Version-sensitive: Azure renames and retires services frequently (Azure AD became Microsoft Entra ID; Azure Stack HCI became Azure Local; Azure Blueprints is scheduled for deprecation; the Azure AI platform has been rebranded more than once). Check learn.microsoft.com, Azure Updates and the product's retirement notices before stating features, limits, regions or prices.

## Contents
1. Azure Landing Zones and the Cloud Adoption Framework
2. Management groups, subscriptions and vending
3. Identity: Microsoft Entra ID
4. Governance: Azure Policy and RBAC
5. Networking
6. Compute selection
7. Storage and databases
8. Security services
9. Monitoring and operations
10. Resilience and DR
11. AI and data
12. IaC and DevOps on Azure
13. Common Azure design mistakes

---

## 1. Azure Landing Zones and CAF

The **Cloud Adoption Framework (CAF)** covers Strategy, Plan, Ready, Adopt, Govern, Secure and Manage. The **Azure Landing Zone (ALZ)** conceptual architecture is the "Ready" reference: a management group hierarchy, platform subscriptions, policy-driven governance and subscription vending.

Design areas (ALZ): Azure billing and Entra tenant, identity and access management, resource organization, network topology and connectivity, security, management, governance, platform automation and DevOps.

Implementation options (verify which are current; Microsoft has been consolidating on Azure Verified Modules, AVM):
- Azure portal accelerator (quick start).
- Bicep: ALZ Bicep / AVM-based ALZ Bicep accelerator.
- Terraform: the AVM-based ALZ Terraform modules (the older `caf-enterprise-scale` module is being superseded; check its status).
- Azure Landing Zones Accelerator bootstrap for CI/CD (GitHub or Azure DevOps).

## 2. Management groups, subscriptions and vending

Reference hierarchy (adapt; recent ALZ versions have adjusted the platform layer, verify):
```
Tenant Root Group
└── <Org> (intermediate root)
    ├── Platform
    │   ├── Management    (Log Analytics, automation, monitoring)
    │   ├── Connectivity  (hub VNets or Virtual WAN, firewalls, DNS, ExpressRoute)
    │   ├── Identity      (domain controllers if needed)
    │   └── Security      (Sentinel / security tooling, in newer ALZ guidance)
    ├── Landing Zones
    │   ├── Corp          (internal, connected to hub, no public endpoints)
    │   └── Online        (internet-facing workloads)
    ├── Sandbox           (isolated, relaxed policy, no hybrid connectivity)
    └── Decommissioned
```
- Subscriptions are the unit of scale, billing and policy assignment boundary for app teams. Default: one subscription per application per environment (or per team) inside Corp/Online.
- Keep the hierarchy shallow (3 to 4 levels below root). Organize by policy need, not org chart.
- **Subscription vending:** automate creation (billing scope via EA/MCA APIs), placement in a management group, spoke VNet peering to hub, RBAC, budgets and tags. The AVM `lz-vending` module (Bicep/Terraform) implements this.
- Quota and limit considerations exist per subscription and region; check current Azure subscription limits documentation.

## 3. Identity: Microsoft Entra ID

- One Entra tenant per organization is the norm; multiple tenants add significant overhead (consider only for hard regulatory separation or M&A transitions).
- **Conditional Access** policies: MFA for all users, phishing-resistant MFA for admins, device compliance, block legacy authentication, location/risk-based controls.
- **Privileged Identity Management (PIM):** just-in-time, approval-based activation for Entra roles and Azure RBAC roles. No standing Owner on production.
- **Managed identities** (system- or user-assigned) for workloads; **workload identity federation** for GitHub Actions, Azure DevOps, Kubernetes and other OIDC issuers. Avoid client secrets.
- **Hybrid identity:** Entra Connect Sync or Entra Cloud Sync from AD DS; password hash sync is the recommended default for resilience; pass-through auth or federation only when required. Entra Domain Services for legacy LDAP/Kerberos apps in Azure, or domain controllers in the Identity subscription.
- Emergency access (break-glass) accounts excluded from Conditional Access, monitored, with FIDO2 keys.

## 4. Governance: Azure Policy and RBAC

- **Azure Policy** effects: `deny`, `audit`, `auditIfNotExists`, `deployIfNotExists` (DINE), `modify`, `append`, `denyAction`, `disabled`. Group policies into initiatives; assign at management group scope; use exemptions with expiry for exceptions. DINE/modify assignments need a managed identity with the right roles.
- ALZ default policy assignments cover: allowed locations, deny public IPs in Corp, enforce diagnostic settings to Log Analytics, Defender for Cloud plans, deny RDP/SSH from internet, require tags, private DNS zone integration for private endpoints, and more. Review them; do not apply blindly.
- Regulatory compliance initiatives in Defender for Cloud / Azure Policy map controls to frameworks (CIS, NIST SP 800-53, ISO 27001, PCI DSS); check current built-ins.
- **Azure RBAC:** assign roles to groups at the highest scope that is still least privilege; custom roles where built-ins are too broad. Avoid classic administrator roles (retired).
- **Resource locks** (CanNotDelete, ReadOnly) on platform resources.
- **Tags:** enforce with policy (`modify` to inherit from resource group or subscription).
- Azure Blueprints is being deprecated; use Template Specs, Deployment Stacks and policy instead.

## 5. Networking

### Topology choice
| Option | Fit | Notes |
|---|---|---|
| **Hub-spoke (customer-managed)** | Most enterprises wanting full control | Hub VNet with Azure Firewall or NVAs, VPN/ExpressRoute gateways, Bastion; spokes peered; UDRs force traffic through the firewall |
| **Azure Virtual WAN** | Many regions/branches, SD-WAN integration, simpler global transit | Microsoft-managed hubs; secured hubs with Azure Firewall; routing intent; less granular control than self-managed |

- **Virtual network peering:** non-transitive; spoke-to-spoke traffic routes through the hub firewall (UDR) or Virtual WAN hub. Azure Virtual Network Manager can manage connectivity configurations (hub-spoke, mesh) and security admin rules at scale.
- **Subnets and controls:** NSGs per subnet (and ASGs for grouping), UDRs, service endpoints (legacy) vs **Private Endpoints** (preferred) for PaaS. Private Endpoints require **Private DNS zones** linked to the hub/DNS VNets; centralize zones in Connectivity and use policy to auto-register.
- **DNS:** Azure DNS Private Resolver (inbound/outbound endpoints, forwarding rulesets) for hybrid DNS without DNS VMs.
- **Hybrid:** VPN Gateway (site-to-site, point-to-site); **ExpressRoute** (private peering for VNets, Microsoft peering for Microsoft 365/PaaS public endpoints where approved). Resilience: two circuits in different peering locations for critical workloads, zone-redundant gateways, VPN as backup. ExpressRoute Global Reach connects on-prem sites via Microsoft's backbone; ExpressRoute Direct for dedicated ports; FastPath to bypass the gateway for data path (feature support varies; verify). Consider MACsec or IPsec over ExpressRoute for encryption.
- **Inbound:** Azure Front Door (global L7, WAF, CDN), Application Gateway with WAF (regional L7), Azure Load Balancer (L4), Traffic Manager (DNS). DDoS Network Protection or IP Protection for public endpoints.
- **Egress:** Azure Firewall (Standard/Premium with TLS inspection and IDPS in Premium) in the hub; NAT Gateway for scalable SNAT. Note Microsoft's change to default outbound access for new VNets (explicit outbound required for new subnets; verify current timeline).
- **Management access:** Azure Bastion instead of public RDP/SSH; JIT VM access via Defender for Cloud.

## 6. Compute selection

| Need | Prefer | Notes |
|---|---|---|
| Event-driven functions | **Azure Functions** (Flex Consumption, Premium, Dedicated plans) | Check plan features: VNet integration, cold start behaviour, limits |
| Containers without managing Kubernetes | **Azure Container Apps** | Built on Kubernetes + KEDA + Dapr; scale to zero; jobs; good default for microservices without a platform team |
| Web apps and APIs | **App Service** | Mature PaaS; deployment slots; VNet integration; App Service Environment v3 for isolation |
| Full Kubernetes | **AKS** (consider AKS Automatic) | See `kubernetes.md`; Entra integration, workload identity, Azure CNI options (overlay), node pools |
| VMs | Virtual Machines, VM Scale Sets | Azure Hybrid Benefit for Windows Server/SQL licences; Azure Update Manager for patching |
| VMware | Azure VMware Solution (AVS) | Dedicated hosts, HCX for migration; verify licensing model post-Broadcom |
| Hybrid management | **Azure Arc** (servers, Kubernetes, data services), **Azure Local** (on-prem HCI) | Extends Azure Policy, Defender, Monitor to non-Azure resources |
| Batch/HPC | Azure Batch, CycleCloud | |

## 7. Storage and databases

- **Azure Storage:** Blob (hot/cool/cold/archive tiers, lifecycle management, immutability policies, soft delete, versioning), Files (SMB/NFS), Queues, Tables; redundancy options LRS, ZRS, GRS, GZRS (choose per RPO and region support). Disable shared key access and public blob access where possible; use Entra auth and private endpoints.
- Disks: Premium SSD v2, Premium SSD, Ultra Disk, Standard SSD/HDD. Azure NetApp Files for high-performance NFS/SMB.
- **Relational:** Azure SQL Database (single, elastic pools, Hyperscale, serverless), Azure SQL Managed Instance (near-full SQL Server compatibility for lift-and-shift), SQL Server on VMs; Azure Database for PostgreSQL Flexible Server, Azure Database for MySQL Flexible Server.
- **Cosmos DB:** multi-model (NoSQL, MongoDB vCore/RU, Cassandra, Gremlin, Table, PostgreSQL), multi-region writes, five consistency levels (strong, bounded staleness, session, consistent prefix, eventual). RU-based capacity (provisioned, autoscale, serverless); model cost carefully.
- Caching: Azure Cache for Redis / Azure Managed Redis (check product transition).
- Analytics: Microsoft Fabric, Azure Databricks, Synapse (check positioning vs Fabric), Event Hubs, Stream Analytics, Data Factory. See `data-ai-architecture.md`.

## 8. Security services

| Capability | Service |
|---|---|
| CSPM and workload protection | **Microsoft Defender for Cloud** (foundational CSPM free, Defender CSPM, Defender plans for servers, containers, storage, databases, Key Vault, App Service, APIs) |
| SIEM/SOAR | **Microsoft Sentinel** (on Log Analytics; integrated into the Microsoft Defender portal; check current onboarding guidance) |
| Keys and secrets | **Key Vault** (use the RBAC permission model, soft delete and purge protection, private endpoints), Managed HSM, Dedicated HSM/Cloud HSM |
| Identity protection | Entra ID Protection, Conditional Access, PIM |
| Network | Azure Firewall Premium, WAF on Front Door/App Gateway, DDoS Protection, NSG flow logs / VNet flow logs (NSG flow logs are being retired in favour of VNet flow logs; verify) |
| Data governance | Microsoft Purview |
| Confidential computing | Confidential VMs and containers |

## 9. Monitoring and operations

- **Azure Monitor:** metrics, Log Analytics workspaces (central workspace in Management subscription, or per region/compliance boundary), Application Insights (workspace-based, OpenTelemetry distro), alerts and action groups, workbooks, Azure Monitor managed service for Prometheus and Azure Managed Grafana, Container Insights.
- Data collection rules and Azure Monitor Agent (the legacy Log Analytics agent is retired).
- Diagnostic settings enforced with policy (DINE).
- Azure Service Health and Resource Health alerts; Azure Advisor recommendations.
- Azure Update Manager; Azure Automation (check runbook feature status).

## 10. Resilience and DR

- Availability zones: deploy zone-redundant services where the region supports zones; check each service's zone support.
- Region pairs exist for some regions (platform updates sequencing, GRS replication target), but newer regions may have no pair; do not assume a pair; design DR region choice explicitly.
- **Azure Backup** (Recovery Services and Backup vaults, immutable vaults, soft delete, multi-user authorization), **Azure Site Recovery** for VM replication and DR orchestration.
- Database DR: Azure SQL failover groups, active geo-replication; Cosmos DB multi-region; PostgreSQL Flexible geo-redundant backup/read replicas.
- Azure Chaos Studio for fault injection.

## 11. AI and data

- **Azure OpenAI in Azure AI Foundry** (the platform brand has changed; check current name, model availability per region, quotas and data handling terms). Deployment types (standard, provisioned throughput, global/data zone) affect data residency and capacity; choose deliberately.
- Azure AI Search for vector and hybrid retrieval (RAG); Azure Machine Learning for MLOps; GPU VM families and AKS GPU node pools.
- Private endpoints for AI services, managed identity auth, content filtering and abuse monitoring configuration.

## 12. IaC and DevOps on Azure

| Tool | Fit |
|---|---|
| **Bicep** | Native, first-day support for new resource types, what-if, Deployment Stacks |
| Terraform / OpenTofu (azurerm, azapi providers) | Multi-cloud teams; AzAPI for new features before azurerm supports them |
| **Azure Verified Modules (AVM)** | Microsoft-supported modules for Bicep and Terraform; prefer over ad hoc modules |
| ARM templates | Legacy; prefer Bicep |

- **Azure DevOps:** Boards, Repos, Pipelines (YAML), Artifacts, Test Plans; service connections with workload identity federation; environments with approvals and checks. GitHub Actions is Microsoft's strategic CI/CD direction for many customers; both are supported.
- Terraform state in Azure Storage with blob lease locking, private endpoint, Entra auth.

## 13. Common Azure design mistakes

- Deep management group trees mirroring the org chart; policy assignments at subscription level everywhere.
- Private endpoints without centralized Private DNS zones (name resolution breaks across spokes and on-prem).
- Standing Owner assignments; service principals with secrets in pipelines.
- Spoke-to-spoke traffic bypassing the firewall due to missing UDRs, or asymmetric routing with NVAs.
- Assuming every region has zones or a pair, or that a service is zone-redundant by default.
- Log Analytics ingestion without retention and table plan design (cost surprises).
- Single ExpressRoute circuit treated as resilient.
