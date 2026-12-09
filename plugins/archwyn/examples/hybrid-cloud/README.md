# Example engagement: Hybrid connectivity from a VMware data center to AWS and Azure

> Acceptance scenario 4: *"Design connectivity between an on-premises VMware data center and AWS/Azure."* Fictional client; no prices quoted.

## Context and challenge to the brief
The client runs ~600 VMs on vSphere with NSX in one data center, has Microsoft 365 and Entra ID, and is moving customer-facing apps to AWS while some Windows/SQL workloads move to Azure (licensing benefits). **We confirmed the two-cloud split has a workload-level justification (polycloud), not a "same app in both clouds" requirement, so we design connectivity per cloud from a shared colocation edge, and we do not build cloud-to-cloud transit unless an app needs it.** If a cross-cloud flow appears later, route it via the colocation edge or a Cross-Cloud Interconnect/partner fabric, with inspection.

## Requirements and assumptions
| Item | Value | Status |
|---|---|---|
| Bandwidth steady state | 2 to 4 Gbps per cloud, peaks during migration replication | Estimated from WAN monitoring; confirm |
| Latency-sensitive dependencies | SQL clusters used by apps moving to AWS | Must move in the same wave (affinity group) |
| Availability | Tier-1 apps need no single point of failure in connectivity | Requirement |
| Encryption on private links | Required by security policy | Requirement |
| IP space | On-prem uses 10.0.0.0/12; cloud supernets 10.64.0.0/12 (AWS), 10.100.0.0/14 (Azure) | Assumed; validate in IPAM |

## Recommended design
- **Colocation edge in two metros** with the client's routers; cross-connects to AWS Direct Connect and Azure ExpressRoute locations in each metro. Gives physical diversity and a place for future cloud-to-cloud or partner connectivity.
- **AWS:** two dedicated Direct Connect connections in two locations into a Direct Connect gateway associated with Transit Gateway (AWS high-resiliency pattern); Site-to-Site VPN on TGW as backup. Encryption: MACsec on supported dedicated ports, or IPsec over DX where not available.
- **Azure:** two ExpressRoute circuits in two peering locations (or one circuit per location) into a zone-redundant ExpressRoute gateway in the hub; VPN gateway as backup. Encryption: MACsec on ExpressRoute Direct, or IPsec over ExpressRoute. Traffic to spokes forced through Azure Firewall with UDRs.
- **Routing:** eBGP everywhere with BFD; advertise summarized on-prem prefixes; use AS path prepending/local preference so each metro has a defined primary per cloud; ensure symmetric paths through stateful firewalls; respect provider prefix limits (check current values).
- **DNS:** on-prem AD DNS conditionally forwards cloud private zones to Route 53 Resolver inbound endpoints and Azure DNS Private Resolver inbound endpoints (including `privatelink.*` zones); cloud resolvers forward the corporate domain to AD DNS.
- **Identity:** Entra ID (synced from AD with password hash sync) federates to AWS IAM Identity Center; domain controllers extended as an AD site in Azure Identity subscription for Windows workloads needing domain join.
- **VMware migration path:** HCX to Azure VMware Solution was evaluated for the Windows estate; recommended only if the timeline is under 9 months, because native rehost to Azure VMs keeps Hybrid Benefit and avoids a second VMware estate (confirm licensing with vendors).

Diagram: [`diagrams/hybrid-connectivity-model.yaml`](diagrams/hybrid-connectivity-model.yaml) and generated formats.

```mermaid
---
title: Hybrid connectivity - VMware DC to AWS and Azure
---
flowchart LR
  subgraph dc["Primary data center (VMware vSphere + NSX)"]
    vms["VMware workloads<br/>vSphere clusters"]
    fw{{"Perimeter firewalls (HA pair)"}}
    core["Core routers<br/>BGP AS 65010"]
    dns["AD-integrated DNS<br/>conditional forwarders"]
  end
  subgraph colo["Carrier-neutral colocation (2 metros)"]
    edge1["Edge router metro A<br/>cross-connects"]
    edge2["Edge router metro B<br/>cross-connects"]
  end
  subgraph aws["AWS eu-west-1 - Network account"]
    dxgw["Direct Connect gateway<br/>2 x dedicated, 2 locations"]
    tgw["Transit Gateway<br/>inspection VPC attached"]
    r53["Route 53 Resolver endpoints"]
  end
  subgraph azure["Azure West Europe - Connectivity subscription"]
    ergw["ExpressRoute gateway<br/>2 circuits, 2 peering locations"]
    afw{{"Azure Firewall"}}
    dpr["DNS Private Resolver"]
  end
  vms -->|"App traffic"| fw
  fw -->|"Inspected"| core
  core -->|"Dark fiber / MPLS"| edge1
  core -->|"Diverse path"| edge2
  edge1 -->|"DX private VIF, BGP, MACsec"| dxgw
  edge2 -->|"DX private VIF, BGP, MACsec"| dxgw
  edge1 -->|"ER private peering, BGP"| ergw
  edge2 -->|"ER private peering, BGP"| ergw
  dxgw -->|"Transit association"| tgw
  ergw -->|"UDR to firewall"| afw
  dns -->|"Forward aws.example.internal"| r53
  dns -->|"Forward privatelink zones"| dpr
  classDef external fill:#F3F5F8,stroke:#6B7280,stroke-dasharray:4 3
  classDef database fill:#E8F4F8,stroke:#1F2A44
  classDef firewall fill:#FDECEC,stroke:#D64545
  class fw,afw firewall
  style dc fill:none,stroke:#D64545,stroke-dasharray:6 4
  style colo fill:none,stroke:#6B7280,stroke-dasharray:6 4
  style aws fill:none,stroke:#1F2A44,stroke-dasharray:6 4
  style azure fill:none,stroke:#1F2A44,stroke-dasharray:6 4
```

## Options considered
| Option | Pros | Cons | Verdict |
|---|---|---|---|
| VPN only | Fast, cheap to start | Internet variability, throughput limits per tunnel | Interim and backup only |
| Single circuit per cloud | Simpler | Single point of failure | Rejected for tier-1 |
| Colo edge + diverse circuits (recommended) | Resilient, extensible | Colo contracts, more routing to operate | Recommended |
| Carrier SD-WAN / network-as-a-service fabric | Fast provisioning, multi-cloud | Another vendor dependency | Revisit if more sites/clouds |

## Failure scenarios
| Failure | Behaviour |
|---|---|
| One DX/ER circuit or location down | BGP converges to the other metro (BFD speeds detection) |
| Both private paths to one cloud down | VPN backup with reduced bandwidth; prioritize tier-1 traffic |
| Colo metro power loss | Other metro carries all traffic; capacity sized for N-1 |
| DNS resolver endpoint failure | Multiple IPs per endpoint across AZs/zones; forwarders list all |

## Implementation plan (ranges)
Circuit ordering and cross-connects 6 to 12 weeks (carrier dependent; start first). VPN connectivity in week 1 to 2 for pilots. BGP/DNS design and testing 2 to 3 weeks. Failover testing before first production wave.

## Cost (method)
Model: colocation racks and cross-connects (quotes), DX port-hours and data transfer out, ER circuit SKU and gateway, VPN gateways, TGW attachments/processing, firewall processing, carrier circuits between DC and colo. All unverified until quoted/priced.

## Open questions
1. Carrier and colo preferences. 2. Exact encryption requirement (MACsec acceptable?). 3. Which apps need on-prem SQL during transition. 4. VMware licence renewal date.
