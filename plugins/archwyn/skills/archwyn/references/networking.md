# Networking

Cloud and hybrid network architecture: VPC/VNet design, IP planning, routing, DNS, load balancing, firewalls, VPN and dedicated connectivity.

## Contents
1. Network design principles
2. IP address planning
3. VPC/VNet design
4. Topologies
5. Routing
6. DNS
7. Load balancing and edge
8. Network security
9. Hybrid connectivity
10. Network observability
11. Network design deliverables

---

## 1. Network design principles

- Plan IP space once, centrally, for the whole enterprise (on-prem + all clouds); overlaps are the most expensive network mistake to fix later.
- Segment by environment and sensitivity; production and non-production are separate routing domains.
- Prefer private connectivity to managed services (PrivateLink, Private Endpoint, PSC) over internet paths.
- Centralize what needs central control (egress inspection, hybrid connectivity, DNS); distribute what needs scale (app subnets, ingress per app).
- Identity-based controls complement, not replace, network segmentation.
- Design for the failure of any single link, device, AZ or circuit.
- Model data transfer costs: inter-AZ, inter-region, internet egress, transit hub processing and NAT processing all cost money (`finops.md`).

## 2. IP address planning

1. Inventory existing on-prem ranges, partner ranges, VPN client pools, and any cloud ranges in use.
2. Reserve a supernet per cloud per region (for example from RFC 1918 space, avoiding ranges commonly used by partners or home networks such as 192.168.0.0/24 and 10.0.0.0/24 defaults).
3. Allocate per environment, then per account/subscription/project, then per subnet tier and AZ.
4. Size for growth: Kubernetes pod IPs (especially with VPC-native/AWS VPC CNI routable pod IPs), managed service subnet requirements, load balancers, endpoints. Consider overlay networking or secondary CIDRs (including non-RFC1918 ranges such as 100.64.0.0/10 for pods, with care) when IP space is scarce.
5. Record in IPAM (AWS VPC IPAM, Azure IPAM via AVNM or third-party, Infoblox, NetBox) as source of truth.
6. Note provider reservations: each provider reserves a few addresses per subnet (AWS 5, Azure 5, GCP 4 in primary ranges; verify) and some services require dedicated or minimum-size subnets (for example Azure Firewall, Gateway, Bastion subnets; check current sizes).

Example allocation table:

| Scope | CIDR | Notes |
|---|---|---|
| AWS eu-west-1 supernet | 10.64.0.0/12 | All AWS accounts in region |
| Prod | 10.64.0.0/14 | |
| Non-prod | 10.68.0.0/14 | |
| Shared/network | 10.72.0.0/16 | Inspection, endpoints, egress |
| Workload VPC (prod, app X) | 10.64.0.0/20 | 3 AZ x (public /24, app /22, data /24, tgw /28) |

(Illustrative; derive the real plan from the inventory.)

## 3. VPC/VNet design

Subnet tiers per AZ:
- **Public/ingress:** load balancers, NAT gateways (AWS), only resources needing public IPs.
- **Private application:** compute, containers.
- **Private data:** databases, caches; no route to the internet.
- **Transit/attachment:** TGW attachments, gateway subnets, firewall subnets.
- **Endpoints:** interface endpoints / private endpoints (can share the app tier in smaller designs).

Rules: spread across at least two (prefer three) AZs for production; one VPC per account per region by default; avoid giant subnets that mix tiers; tag/label every subnet with purpose.

## 4. Topologies

| Topology | Description | Pros | Cons |
|---|---|---|---|
| Isolated VPCs | No interconnection | Simple, strong isolation | No shared services |
| Peering mesh | VPCs peered pairwise | Low latency, no hub cost | Doesn't scale (n² links), non-transitive |
| Hub-spoke with transit service | AWS TGW / Cloud WAN, Azure hub VNet or Virtual WAN, GCP NCC | Scales, central inspection, segmentation via route tables | Hub cost and data processing charges, hub is critical infrastructure |
| Shared VPC / VPC sharing | One network, many projects/accounts consume subnets | Central control, fewer networks | Blast radius, needs strong IAM on subnets |
| Service networking | AWS VPC Lattice, PrivateLink/PSC producer-consumer, service mesh | App-level connectivity, overlapping CIDRs tolerated | Per-service setup, not general routing |

Default enterprise recommendation: hub-spoke with a provider transit service, separate route domains for prod/non-prod/shared, central inspection for north-south and optionally east-west, hybrid connectivity terminating in the hub.

## 5. Routing

- Use BGP for hybrid; static routes only for simple cases.
- Path control: local preference (inbound to your network), AS path prepending and MED (influence provider's choice), BGP communities supported by each provider (check docs for supported values).
- Avoid asymmetric routing through stateful firewalls: ensure return traffic follows the same inspection path (AWS TGW appliance mode for inspection VPC; Azure UDRs on both sides; GCP ILB next hops with symmetric hashing).
- Summarise routes; mind provider route limits (number of prefixes advertised/received per BGP session or route table; verify).
- Default route (0.0.0.0/0) ownership: decide whether internet egress is via cloud hub or back to on-prem (backhauling adds latency and cost; usually prefer cloud egress with cloud inspection).

## 6. DNS

- One authoritative design: which zones are hosted where, who can create records.
- Cloud private zones for cloud workloads; on-prem DNS for corporate zones.
- Hybrid resolution: inbound resolver endpoints in cloud (on-prem forwards cloud zones to them); outbound endpoints/forwarding rules (cloud forwards corporate zones to on-prem DNS). AWS Route 53 Resolver endpoints; Azure DNS Private Resolver; GCP Cloud DNS forwarding zones and inbound server policies.
- Private endpoint DNS (Azure `privatelink.*` zones, AWS interface endpoint private DNS, GCP PSC DNS) must be centralized and resolvable from on-prem; this is a frequent failure point.
- DNS-based egress filtering (Route 53 Resolver DNS Firewall, Azure Firewall DNS proxy, GCP response policies) for data exfiltration control.

## 7. Load balancing and edge

| Layer | Use | Examples |
|---|---|---|
| Global DNS | Geo/latency/failover routing | Route 53, Traffic Manager, Cloud DNS routing policies |
| Global anycast L7 | Global HTTP(S), CDN, WAF | CloudFront, Azure Front Door, Google global external ALB |
| Global anycast L4 | Static IPs, TCP/UDP acceleration | AWS Global Accelerator, Google global proxy NLB |
| Regional L7 | Path/host routing, TLS termination, auth | ALB, Application Gateway, regional ALB |
| Regional L4 | TCP/UDP, static IPs, PrivateLink | NLB, Azure Load Balancer, passthrough NLB |
| Internal | Service-to-service | Internal LBs, Kubernetes Ingress/Gateway API, service mesh |

TLS: terminate at the edge with managed certificates; re-encrypt to backends for sensitive data; enforce modern TLS policies.

## 8. Network security

- Layers: edge (WAF, DDoS), perimeter firewall (north-south), segmentation (east-west: security groups/NSGs/firewall rules, micro-segmentation), host and workload controls (Kubernetes NetworkPolicy, service mesh mTLS).
- Default deny inbound; restrict egress to required destinations for sensitive environments (FQDN filtering via cloud firewall or proxy).
- No direct SSH/RDP from internet; use Session Manager, Azure Bastion, IAP TCP forwarding.
- Private access to PaaS; disable public endpoints where possible and enforce with policy.
- Inspection placement: centralized (hub firewall; consistent policy, extra hop and cost) vs distributed (per VPC; scales, harder to manage). Choose by compliance need and cost.
- Log everything at boundaries: flow logs (VPC Flow Logs, VNet flow logs, GCP VPC Flow Logs), firewall logs, DNS query logs, WAF logs.

## 9. Hybrid connectivity

| Option | Bandwidth | Setup time | Resilience notes | Encryption |
|---|---|---|---|---|
| Site-to-site VPN over internet | Per-tunnel limits apply (verify per provider) | Hours to days | Two tunnels per connection; use dual on-prem devices | IPsec built in |
| Dedicated private connection (Direct Connect, ExpressRoute, Dedicated Interconnect) | 1 to 100 Gbps ports (provider-dependent) | Weeks to months (cross-connects, carriers) | Diverse locations and devices per provider resiliency guidance | Not encrypted by default; MACsec (supported port types) or IPsec overlay |
| Partner/hosted connection | Sub-1 Gbps to multi-Gbps | Days to weeks | Depends on partner; check SLA | As above |
| SD-WAN integration | Varies | Varies | Provider integrations (Cloud WAN, Virtual WAN, NCC) | IPsec |
| Cross-cloud | Cross-Cloud Interconnect (GCP), partner fabrics (Equinix, Megaport) | Weeks | Redundant connections | As above |

Design: two circuits in two locations for critical workloads plus VPN backup; BGP with BFD; test failover; document SLAs per provider (each publishes topology requirements to qualify for a given SLA).

## 10. Network observability

- Flow logs to central log storage with retention aligned to compliance.
- Reachability analysis tools (AWS Reachability Analyzer and Network Access Analyzer, Azure Network Watcher, GCP Connectivity Tests).
- Synthetic monitoring across hybrid paths; BGP session and circuit utilization alarms.

## 11. Network design deliverables

- Topology diagram (hub/spokes, regions, hybrid links, inspection points, boundaries).
- IP plan table and IPAM configuration.
- Routing design (route tables per segment, BGP policy).
- DNS design (zones, resolvers, forwarding).
- Security design (firewall policy model, segmentation matrix showing which segments can talk on which ports).
- Connectivity design (circuits, locations, bandwidth, failover behaviour).
- Cost drivers (transit, NAT, egress, circuits).

Segmentation matrix example:

| From \ To | Prod | Non-prod | Shared services | On-prem | Internet |
|---|---|---|---|---|---|
| Prod | Allowed (app-defined) | Deny | Allowed (DNS, AD, CI agents) | Allowed (listed ports) | Via firewall, FQDN allow-list |
| Non-prod | Deny | Allowed | Allowed | Limited | Via firewall |
| On-prem | Listed apps | Listed apps | Allowed | n/a | n/a |
