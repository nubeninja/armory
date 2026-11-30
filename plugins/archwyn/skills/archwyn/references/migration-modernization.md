# Migration and Modernization

Cloud migration strategy, the 7 Rs, discovery and dependency mapping, wave planning, cutover, modernization patterns, VMware exit and tooling.

## Contents
1. Migration program phases
2. Portfolio disposition: the 7 Rs
3. Discovery and dependency mapping
4. Wave planning
5. Migration patterns by workload type
6. Data migration
7. Cutover and rollback
8. Modernization patterns
9. Tooling by provider
10. Program governance and risks
11. Migration plan outputs

---

## 1. Migration program phases

Common across provider methodologies (AWS: Assess, Mobilize, Migrate and Modernize; Microsoft CAF: Strategy, Plan, Ready, Adopt; Google: Assess, Plan, Deploy, Optimize):

| Phase | Activities | Exit criteria |
|---|---|---|
| Assess | Business case, discovery, portfolio analysis, TCO, readiness | Approved business case and target disposition per app |
| Mobilize / Plan | Landing zone, operating model, skills, migration factory, pilot migrations, wave plan | Landing zone live; pilots migrated; waves agreed |
| Migrate | Wave execution, testing, cutover, hypercare | Apps running in target, SLAs met, source decommissioned |
| Optimize / Modernize | Rightsizing, commitments, modernization backlog | Cost and performance targets met |

## 2. Portfolio disposition: the 7 Rs

| R | Meaning | When | Effort |
|---|---|---|---|
| Retire | Decommission | Unused or redundant apps (often a meaningful share of a portfolio) | Low |
| Retain | Keep where it is (for now) | Not ready, recently upgraded, compliance, low value of moving | Low |
| Rehost (lift and shift) | Move VMs as-is to IaaS | Speed, data center exit deadlines | Low-medium |
| Relocate | Move hypervisor-level (for example VMware to a hyperscaler VMware service) | Fast VMware exit without conversion | Low-medium |
| Replatform (lift, tinker and shift) | Small optimizations (managed DB, containers) without code change | Quick wins on ops burden | Medium |
| Repurchase | Move to SaaS | Commodity capabilities (CRM, HR, email) | Medium |
| Refactor / re-architect | Redesign for cloud-native | Business needs agility/scale and the app is strategic | High |

Decision tree (simplified): Still needed? (no → Retire) → Can't move yet? (→ Retain) → SaaS equivalent that fits? (→ Repurchase) → Strategic and needs change? (→ Refactor) → Quick managed-service gains? (→ Replatform) → VMware estate under time pressure? (→ Relocate) → otherwise Rehost, then optimize.

## 3. Discovery and dependency mapping

- Data sources: CMDB (verify, often stale), agent-based or agentless discovery (Application Discovery Service / Migration Evaluator, Azure Migrate appliance, Google Migration Center), network flow analysis, APM, interviews with app owners.
- Collect: servers (CPU, RAM, disk, utilization over 2 to 4+ weeks to capture cycles), OS/DB versions, installed software, dependencies (inbound/outbound connections), licensing, owners, criticality, compliance, RTO/RPO, change windows.
- Build **affinity groups:** apps and servers that must move together because of latency or tight coupling.
- Identify blockers: unsupported OS, hardware dongles, licensing restrictions, mainframe dependencies, hard-coded IPs, latency-sensitive dependencies on systems staying on-prem.

## 4. Wave planning

- Pilot wave: 2 to 5 low-risk but representative apps to prove the factory, tooling, runbooks, network and operations.
- Subsequent waves: group by affinity, business unit, technology pattern, and risk; increase velocity as the factory matures.
- Constraints: change freezes, business calendars, licence and contract dates, team capacity, data transfer bandwidth.
- Each wave has: app list, migration pattern per app, owners, pre-requisites, test plan, cutover window, rollback plan, go/no-go criteria, hypercare.
- Migration factory roles: wave planner, migration engineers, app owners/testers, network/security engineers, cutover lead, ops handover.
- Velocity is an estimate: present expected servers/apps per wave as ranges and calibrate after the pilot.

## 5. Migration patterns by workload type

| Workload | Typical pattern |
|---|---|
| Standard Linux/Windows VMs | Rehost with block-level replication (AWS Application Migration Service, Azure Migrate, Google Migrate to Virtual Machines) |
| VMware estate | Relocate via HCX to hyperscaler VMware service, then progressively replatform; or convert VMs to native IaaS |
| Databases | Replatform to managed (RDS/Aurora, Azure SQL MI, Cloud SQL/AlloyDB) via native replication or DMS tools; heterogeneous conversion only with clear benefit |
| Web apps on app servers | Replatform to containers or PaaS (App Service, Elastic Beanstalk, Cloud Run) |
| File shares | Managed file services (FSx, Azure Files, Filestore, NetApp) with sync tools (DataSync, Azure File Sync, Storage Transfer Service) |
| SAP | Specialist path (certified instance types, HANA sizing, provider SAP programs) |
| Mainframe | Retain, rehost via emulation, refactor/convert, or replace; long programs; specialist tooling (check current provider mainframe modernization services) |
| Commodity apps | Repurchase as SaaS |

## 6. Data migration

- Size and bandwidth: transfer time ≈ data volume / effective bandwidth (account for utilization ceilings and protocol overhead); show the calculation.
- Online (replication, sync) vs offline (physical devices such as AWS Snowball, Azure Data Box, Google Transfer Appliance; check current availability).
- Database cutover: initial load + CDC replication, then short cutover; validate row counts/checksums; plan for sequences, triggers, jobs, collations.
- Data validation and reconciliation plan with sign-off by data owners.

## 7. Cutover and rollback

Cutover runbook: pre-checks, freeze, final sync, stop source, final validation, DNS/load balancer switch, smoke tests, business validation, go/no-go checkpoints with times, communications, rollback triggers, hypercare.

Rollback: keep the source intact and replication reversible until the rollback deadline; define the point of no return (for example after new writes in target that can't be replayed back); rehearse cutover in a non-production run.

## 8. Modernization patterns

- **Strangler fig:** route functionality incrementally from the monolith to new services behind a facade/gateway.
- **Branch by abstraction**, **anti-corruption layer** for legacy integration.
- **Database decomposition:** split shared databases by bounded context; use CDC/outbox for synchronization during transition.
- **Containerize then optimize:** move to managed containers first, refactor hot spots later.
- **Serverless for edges:** event handlers, integrations, scheduled jobs.
- **Managed services:** replace self-managed middleware (queues, caches, search) with managed equivalents.
- Use AI-assisted modernization tools where they fit (provider transformation services for .NET/Java/mainframe; verify scope), with human review.
Prioritize modernization by business value and change frequency, not technical elegance.

## 9. Tooling by provider (verify current names and scope)

| Need | AWS | Azure | Google Cloud |
|---|---|---|---|
| Discovery/assessment | Application Discovery Service, Migration Evaluator, Migration Hub (check status), AWS Transform | Azure Migrate (discovery and assessment) | Migration Center |
| Server migration | Application Migration Service (MGN) | Azure Migrate (server migration) | Migrate to Virtual Machines |
| Database migration | Database Migration Service (DMS), Schema Conversion | Azure Database Migration Service, Data Migration extension | Database Migration Service |
| VMware | VMware Cloud on AWS, Amazon EVS, HCX | Azure VMware Solution, HCX | Google Cloud VMware Engine, HCX |
| Containers | App2Container (check status) | Azure Migrate app containerization (check status) | Migrate to Containers |
| Data transfer | DataSync, Snowball, Transfer Family | Data Box, AzCopy, File Sync | Storage Transfer Service, Transfer Appliance |
| Incentive programs | Migration Acceleration Program (MAP) | Azure Migrate and Modernize / Innovate programs | Google Cloud migration incentive programs |

Incentive programs change; tell the client to engage the provider account team rather than quoting terms.

## 10. Program governance and risks

Top risks: incomplete discovery (hidden dependencies), latency between split tiers, licensing surprises (Oracle, Microsoft, VMware), skills gaps, network bandwidth/circuit delays, security approvals late, cost overruns from dual running and un-optimized rehosts, data migration windows too short, business availability for testing.

Governance: program board, weekly wave status, RAID log, migration KPIs (apps migrated vs plan, defects, rollback count, cost vs forecast, decommissioned servers).

## 11. Migration plan outputs

Use `templates/migration-plan.md`: business case summary, scope and portfolio disposition, target landing zone, wave plan, migration patterns, data migration plan, cutover and rollback approach, testing strategy, operating model and handover, timeline (ranges), resources, risks, decommissioning plan.
