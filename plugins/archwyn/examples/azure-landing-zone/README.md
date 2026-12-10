# Example engagement: Enterprise Azure landing zone

> Acceptance scenario 2: *"Design an enterprise Azure landing zone using Management Groups, subscriptions, Azure Policy, Entra ID and Hub-Spoke networking."* Fictional client; no prices quoted.

## Executive summary
**Recommendation: adopt the Azure Landing Zone (ALZ) reference hierarchy deployed with Azure Verified Modules, customer-managed hub-spoke networking with Azure Firewall Premium, policy-driven governance at management group scope, and subscription vending per application and environment.** Virtual WAN was considered and is deferred (two regions, no SD-WAN integration need). Estimated foundation effort 8 to 12 weeks for 3 to 5 engineers (assumes Entra ID already in place and ExpressRoute circuit ordered early).

## Key decisions
| Decision | Recommended | Alternatives | Rationale | Revisit when |
|---|---|---|---|---|
| Hierarchy | ALZ: Platform (Management, Connectivity, Identity, Security), Landing Zones (Corp, Online), Sandbox, Decommissioned | Org-chart-based tree | Policy inheritance follows the tree; organize by policy need | Regulatory scopes need separate MGs |
| Network | Hub-spoke, Azure Firewall Premium, UDRs | Virtual WAN secured hubs | Full control of routing and NVA options; 2 regions | More than ~3 regions or many branches |
| IaC | Bicep with AVM ALZ modules | Terraform AVM ALZ | Team skills (Bicep), first-day resource support | Multi-cloud team standardizes on Terraform |
| Identity | Single Entra tenant, PIM for Azure roles, workload identity federation for pipelines | Multiple tenants | One identity plane; multi-tenant adds major overhead | M&A or legal separation |
| Policy rollout | Assign in DoNotEnforce, review compliance, then enforce | Enforce immediately | Avoid breaking existing deployments | n/a |

## Design highlights
- **Management groups:** see [`bicep/main.bicep`](bicep/main.bicep) (EXAMPLE).
- **Policy:** allowed locations ([`bicep/policy-allowed-locations.bicep`](bicep/policy-allowed-locations.bicep)), deny public IP in Corp, deny RDP/SSH from internet, enforce diagnostic settings (DINE), Defender for Cloud plans, private DNS zone registration for private endpoints, required tags with modify-inherit.
- **Identity:** Conditional Access (MFA all users, phishing-resistant for admins, block legacy auth), PIM with approval for Owner/Contributor at MG scope, two break-glass accounts with FIDO2 keys excluded from CA and monitored.
- **Network:** hub VNet per region in Connectivity subscription: AzureFirewallSubnet, GatewaySubnet (ExpressRoute + VPN backup), AzureBastionSubnet, DNS Private Resolver subnets. Spokes peered to hub; UDR 0.0.0.0/0 and on-prem prefixes to the firewall; spoke-to-spoke via firewall. Private DNS zones for `privatelink.*` centralized in Connectivity and linked to hub; on-prem DNS forwards those zones to the resolver inbound endpoint.
- **Management:** central Log Analytics workspace (table plans and retention designed for cost), Sentinel in the Security subscription/workspace, Azure Monitor Agent with data collection rules, Update Manager.
- **Vending:** AVM `lz-vending` creates subscription, places it in Corp/Online, peers spoke, assigns RBAC groups, sets budgets.

Diagram: [`diagrams/landing-zone-model.yaml`](diagrams/landing-zone-model.yaml) and generated formats.

```mermaid
---
title: Azure landing zone - hub-spoke
---
flowchart LR
  entra[/"Entra ID<br/>Conditional Access, PIM"/]
  subgraph onprem["On-premises"]
    users(["Employees"])
    dcr[/"Edge routers<br/>BGP"/]
  end
  subgraph tenant["Entra tenant / management groups"]
    subgraph conn["Connectivity subscription"]
      subgraph hub["Hub VNet 10.100.0.0/22"]
        er["ExpressRoute gateway<br/>zone-redundant"]
        afw{{"Azure Firewall Premium<br/>forced tunneling via UDR"}}
        dnsr["DNS Private Resolver<br/>inbound/outbound"]
        bastion["Azure Bastion"]
      end
    end
    subgraph mgmt["Management subscription"]
      law[("Log Analytics + Sentinel")]
    end
    subgraph corp["Corp landing zone subscription"]
      subgraph spoke["Spoke VNet 10.101.0.0/22"]
        app["App Service (VNet integrated)<br/>private endpoint"]
        sql[("Azure SQL Database<br/>private endpoint")]
      end
    end
  end
  dcr -->|"ExpressRoute private peering"| er
  er -->|"Inspect on-prem to spokes"| afw
  afw -->|"VNet peering + UDR"| app
  app -->|"TDS 1433 over private endpoint"| sql
  users -->|"Sign-in (MFA)"| entra
  app -->|"privatelink zone resolution"| dnsr
  app -.->|"Diagnostic settings (policy-enforced)"| law
  bastion -->|"Admin access (no public RDP/SSH)"| app
  classDef external fill:#F3F5F8,stroke:#6B7280,stroke-dasharray:4 3
  classDef database fill:#E8F4F8,stroke:#1F2A44
  classDef firewall fill:#FDECEC,stroke:#D64545
  class dcr,entra external
  class sql database
  class afw firewall
  style onprem fill:none,stroke:#D64545,stroke-dasharray:6 4
  style tenant fill:none,stroke:#1F2A44,stroke-dasharray:6 4
  style conn fill:none,stroke:#1F2A44,stroke-dasharray:6 4
  style hub fill:none,stroke:#0FA3B1,stroke-dasharray:6 4
  style mgmt fill:none,stroke:#1F2A44,stroke-dasharray:6 4
  style corp fill:none,stroke:#1F2A44,stroke-dasharray:6 4
  style spoke fill:none,stroke:#0FA3B1,stroke-dasharray:6 4
```

## Validation
| Check | Result |
|---|---|
| Spoke cannot bypass firewall | UDR + policy denying route table changes by app teams |
| Private endpoint resolution from on-prem | Conditional forwarding to resolver inbound endpoint; test per zone |
| Zone failure | Zone-redundant firewall and gateways (confirm region supports zones) |
| ExpressRoute outage | VPN gateway backup with BGP; second circuit in another peering location for tier-1 |
| Policy regression | What-if + DoNotEnforce stage + compliance review before enforcement |

## Cost (method)
Price in the Azure Pricing Calculator or Retail Prices API: Azure Firewall Premium (deployment hours + data processed), ExpressRoute circuit and gateway SKU, VPN gateway, Bastion SKU, DNS Private Resolver endpoints, Log Analytics ingestion and retention, Sentinel, Defender plans per resource. All unverified until priced; exclude EA/MCA discounts and support.

## Roadmap and risks
Phases: Mobilize (1 to 2 weeks), Platform foundation (4 to 6), Connectivity (4 to 8, parallel, gated by circuit), Vending and first landing zones (2 to 4), Handover (1 to 2). Top risks: ExpressRoute lead time (order early, VPN interim), DINE policies needing managed identity permissions (pre-create role assignments), Log Analytics cost growth (table plans, retention, DCR filtering).

## Open questions
1. Approved regions and residency constraints. 2. Existing ExpressRoute circuits/providers. 3. Sentinel ownership (SOC) and workspace design. 4. Existing subscriptions to migrate into the hierarchy.
