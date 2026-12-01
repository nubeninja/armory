# Hybrid Cloud, On-Premises, Private Cloud and Edge

VMware, OpenShift, bare-metal Kubernetes, Hyper-V, data centers, Active Directory, DNS/DHCP, enterprise networking, storage, backup, data center migration, hybrid identity and connectivity.

> Version-sensitive: VMware licensing, packaging and partner programs changed substantially after Broadcom's acquisition (late 2023). Hyperscaler VMware services also changed. Verify current product availability, licensing terms and support dates with the vendors before advising.

## Contents
1. When hybrid is the right answer
2. Hybrid architecture patterns
3. VMware vSphere and VMware Cloud Foundation
4. Alternatives to VMware
5. OpenShift and bare-metal Kubernetes
6. Traditional data center components
7. Hybrid identity
8. Hybrid connectivity
9. Hybrid management planes
10. Edge computing
11. Data center exit and migration
12. Hybrid design checklist

---

## 1. When hybrid is the right answer

Hybrid is a deliberate end state, not just a migration phase, when:
- Data residency, sovereignty or regulation requires on-prem or in-country processing.
- Latency to plant equipment, trading venues, hospitals or retail sites requires local compute.
- Workloads have stable, high utilization where owned hardware has better TCO (model it; include staff, facilities, refresh, licensing).
- Mainframe or specialised hardware cannot move yet.
- Sunk investments with years of depreciation remaining.

Hybrid is a transitional state during migrations. Name which applies; it changes how much to invest in hybrid tooling.

## 2. Hybrid architecture patterns

| Pattern | Description | Fit |
|---|---|---|
| Tiered hybrid | Front ends in cloud, back-end systems of record on-prem | Modernizing customer-facing apps first |
| Partitioned | Different apps in different environments by policy | Regulated data on-prem, the rest in cloud |
| Cloud bursting | On-prem baseline, cloud for peaks | Batch/HPC; needs portable workloads and data locality planning; often harder than expected |
| Edge hybrid | Local processing at sites, cloud for aggregation and management | Retail, manufacturing, IoT |
| Backup/DR to cloud | Cloud as DR site or backup target | Replace a secondary data center |
| Consistent platform | Same platform on-prem and in cloud (OpenShift, Kubernetes, VMware) | Portability requirement and skills already in place |

## 3. VMware vSphere and VMware Cloud Foundation

- Components: ESXi hosts, vCenter Server, vSAN (HCI storage), NSX (network virtualization, micro-segmentation, distributed firewall), Aria (operations/automation; check current naming), HCX (migration and network extension), SDDC Manager in VCF.
- VCF is the full private cloud stack (compute, storage, network, management) with lifecycle automation; Broadcom's packaging now centres on VCF and vSphere Foundation subscriptions (verify).
- Design concerns: cluster sizing (N+1 or N+2 host failure tolerance), vSAN storage policies, DRS/HA settings, NSX segmentation, lifecycle management, backup integration (VADP-based tools), licensing per core with minimums (verify current rules).
- Hyperscaler VMware services: VMware Cloud on AWS, Amazon EVS, Azure VMware Solution, Google Cloud VMware Engine. They allow rehosting VMs without conversion using HCX (live vMotion, bulk, replication-assisted). Check current regions, host types, and licensing (some now require bring-your-own VCF subscription).

## 4. Alternatives to VMware

When the client wants to reduce VMware dependency, compare: Microsoft Hyper-V / Azure Local, Nutanix AHV, Red Hat OpenShift Virtualization (KubeVirt-based), Proxmox VE, OpenStack, KVM-based platforms, or migrating VMs to native cloud IaaS. Evaluate: feature parity (HA, live migration, storage, backup integration), operational skills, third-party tooling support (backup, monitoring, security agents), conversion effort, support model and licensing. Do not state relative prices without quotes.

## 5. OpenShift and bare-metal Kubernetes

- **Red Hat OpenShift:** enterprise Kubernetes with integrated registry, routes, OperatorHub, security context constraints (SCCs), built-in monitoring, GitOps (Argo CD based), Pipelines (Tekton), Virtualization. Runs on-prem (bare metal, vSphere), and as managed services (ROSA on AWS, ARO on Azure, OpenShift Dedicated). Good for regulated enterprises that want one supported platform across environments.
- **Bare-metal Kubernetes:** needs answers for load balancing (MetalLB, BGP with top-of-rack switches, or hardware LBs), storage (Rook-Ceph, Longhorn, vendor CSI drivers for SAN), node lifecycle (Cluster API with Metal3, Talos, Rancher/RKE2), upgrades, etcd backup. Operational burden is significant; justify against managed offerings.
- See `kubernetes.md` for cluster design.

## 6. Traditional data center components

| Area | Design considerations |
|---|---|
| Compute | Server refresh cycles, virtualization density, NUMA/licensing, firmware management |
| Storage | SAN (FC/iSCSI), NAS (NFS/SMB), object (S3-compatible), tiers, replication, snapshots, capacity growth |
| Backup | 3-2-1-1-0 rule (3 copies, 2 media, 1 off-site, 1 immutable/offline, 0 errors on verified restore); backup software, immutable repositories, tape or cloud tier |
| Network | Spine-leaf data center fabric, core/distribution/access for campus, VLANs/VRFs, routing (OSPF/BGP), load balancers (F5, Citrix NetScaler, HAProxy), firewalls (Palo Alto, Fortinet, Check Point, Cisco), segmentation |
| DNS/DHCP/IPAM | AD-integrated DNS or BIND/Infoblox; DHCP failover; IPAM as source of truth for cloud CIDR allocation too |
| Facilities | Power, cooling, rack space, contracts and exit dates |
| Operations | ITSM (ServiceNow etc.), monitoring, patching, CMDB |

## 7. Hybrid identity

- **Active Directory** stays the authority for on-prem resources in most enterprises. Cloud identity strategy:
  - Entra ID with Entra Connect / Cloud Sync (password hash sync recommended for resilience).
  - AWS IAM Identity Center federated to Entra ID or Okta; AWS Managed Microsoft AD or AD Connector for Windows workloads needing domain join.
  - Google Cloud Identity with Google Cloud Directory Sync or federation; Managed Service for Microsoft Active Directory for domain-joined workloads.
- Extending AD into cloud: domain controllers in a cloud identity VNet/VPC as an additional site with its own AD site and subnets, or managed AD services. Mind replication traffic, FSMO placement, and tiered admin model.
- Privileged access: tiered admin model (Tier 0/1/2), PAWs, PAM tooling; no domain admin credentials on cloud VMs that lower-tier admins manage.
- Kerberos/LDAP-dependent apps influence migration sequencing; identify them in discovery.

## 8. Hybrid connectivity

Provider services: AWS Site-to-Site VPN and Direct Connect; Azure VPN Gateway and ExpressRoute; Google Cloud HA VPN and Cloud Interconnect (Dedicated/Partner), Cross-Cloud Interconnect between clouds.

Design steps (details in `networking.md`):
1. Bandwidth: measure current WAN usage plus migration replication plus steady-state hybrid traffic; size with headroom.
2. Latency: identify chatty app tiers that must move together (latency-sensitive dependencies across the link are the top cause of post-migration performance problems).
3. Resilience: two physically diverse circuits in different provider locations for critical workloads; VPN as backup; BGP with BFD; follow each provider's resiliency guidance.
4. Routing: BGP communities/AS path prepending/local preference for path control; avoid asymmetric routing through stateful firewalls; summarise prefixes; check route limits per provider (verify).
5. IP plan: no overlaps between on-prem and cloud; reserve cloud supernets in enterprise IPAM.
6. DNS: conditional forwarding both ways (on-prem DNS forwards cloud private zones to cloud resolvers; cloud resolvers forward corporate domains to on-prem DNS).
7. Security: encryption over private circuits where required (MACsec or IPsec), firewall inspection at the boundary, segmentation per environment.
8. Lead times: dedicated circuits and cross-connects can take weeks to months; start procurement in the Mobilize phase.

## 9. Hybrid management planes

| Plane | Scope |
|---|---|
| Azure Arc | Servers, Kubernetes, SQL Server outside Azure under Azure Policy, Defender, Monitor, Update Manager |
| AWS Systems Manager hybrid activations, EKS Anywhere / EKS Hybrid Nodes, Outposts | Manage on-prem servers and Kubernetes nodes from AWS (verify product status) |
| GKE (fleet management, attached clusters), Google Distributed Cloud | Manage Kubernetes across environments |
| Red Hat OpenShift + Advanced Cluster Management | Multi-cluster Kubernetes across any infrastructure |
| Rancher | Multi-cluster Kubernetes management |
| Terraform/Ansible | Provisioning and configuration across all environments |

Recommend one primary management plane aligned to the primary cloud and skills; avoid stacking several.

## 10. Edge computing

- Use cases: retail stores, factories, telco, vehicles, remote sites with intermittent connectivity, real-time inference.
- Constraints: limited hands-on support, physical security, intermittent connectivity, small footprint, fleet scale (hundreds to thousands of sites).
- Patterns: lightweight Kubernetes (K3s, MicroK8s, Talos), GitOps pull model (Flux/Argo CD) so sites converge when connected, store-and-forward messaging (MQTT brokers), local data buffering, remote attestation and zero-touch provisioning, central fleet observability with local buffering.
- Provider options: AWS Outposts, Local Zones, Wavelength, IoT Greengrass; Azure Local, Azure IoT Edge, Arc-enabled Kubernetes; Google Distributed Cloud. Verify current offerings and regions.

## 11. Data center exit and migration

See `migration-modernization.md` for the 7 Rs and wave planning. Hybrid-specific points:
- Contract end date sets the critical path; work backwards with buffer.
- Network extension (HCX L2 extension, or re-IP) choice affects cutover risk; plan to remove L2 extensions after migration to avoid permanent tromboning.
- Move tightly coupled groups together (affinity groups from dependency mapping).
- Keep a rollback path per wave until hypercare ends.
- Decommission: data sanitization (NIST SP 800-88 media sanitization guidance), asset disposal, licence true-down, contract exits.

## 12. Hybrid design checklist

- [ ] Reason for hybrid stated (end state vs transitional).
- [ ] Workload placement criteria documented.
- [ ] Identity integration and admin tiering defined.
- [ ] Connectivity: bandwidth, latency, resilience, routing, DNS, encryption.
- [ ] Non-overlapping IP plan in a single IPAM.
- [ ] Unified security monitoring across on-prem and cloud.
- [ ] Unified observability and ITSM integration.
- [ ] Backup and DR spanning both environments; restores tested.
- [ ] Licensing implications (VMware, Microsoft, Oracle) checked with vendors.
- [ ] Operating model: who runs what, skills plan.
