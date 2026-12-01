# Consulting Methodology

How to run a cloud consulting engagement end to end. Use with the phase table in SKILL.md.

## Contents
1. Engagement sizing
2. Phase 1: Discovery and requirements
3. Phase 2: Current-state assessment
4. Phase 3: Target-state architecture
5. Phase 4: Architecture validation
6. Phase 5: Implementation planning
7. Phase 6: Implementation artifacts
8. Phase 7: Documentation and delivery
9. Architecture review method
10. Estimation rules
11. Challenging the brief: common anti-patterns

---

## 1. Engagement sizing

Pick the depth before writing anything.

| Request shape | Depth | Output |
|---|---|---|
| Factual or "how do I" question | Answer | Direct answer, caveats, link to verify |
| Focused design ("design a VPC for 3 envs") | Focused design | Assumptions, design, diagram, trade-offs, next steps |
| Comparison or decision | Decision | Decision matrix, recommendation, revisit triggers |
| Full engagement ("migrate our DC", "landing zone for the group") | Engagement | All relevant phases, 22-section document, registers, roadmap, optional deck |
| Review of an existing design | Review | Findings by severity, risk, prioritized remediation roadmap |

If the user gives a large brief with little context, deliver Phase 1 outputs (questionnaire, assumptions, provisional scope) plus a provisional target architecture clearly marked as based on assumptions. That respects their time and still surfaces the decisions they must make.

## 2. Phase 1: Discovery and requirements

**Do not jump into design.** The highest-leverage questions are the ones whose answers change the architecture.

### Decision-changing questions (ask these first)
1. What business outcome is this for, and how will success be measured (cost, speed to market, resilience, compliance deadline, exit a data center by date X)?
2. Workload profile: what kind of applications (web, batch, data, packaged COTS, mainframe), how many, how critical?
3. Scale and growth: users, requests/s, data volume, growth rate, seasonality.
4. Availability and recovery targets per tier: SLA, RTO, RPO.
5. Regulatory and compliance scope: PCI DSS, HIPAA, GDPR, data residency, sector regulators, SOC 2, ISO 27001.
6. Existing estate and commitments: current cloud(s), enterprise agreements, licensing (Microsoft, Oracle, VMware), data center contract end dates.
7. Team: size, skills, operating model (central platform team, product teams, MSP), on-call maturity.
8. Budget envelope and funding model (capex vs opex, chargeback).
9. Hard constraints: mandated providers, tools, regions, network, identity provider.
10. Timeline and key dates.

Ask at most ~7 questions at once, grouped by theme, each with a short note on why it matters. Offer defaults ("if unknown I'll assume 99.9% and RPO 15 min").

### Full discovery questionnaire (send as a document for larger engagements)
- **Business:** drivers, stakeholders and decision makers, success metrics, budget, timeline, risk appetite.
- **Applications:** inventory, architecture, languages/frameworks, dependencies, data stores, integration points, licensing, owners, criticality, change frequency.
- **Infrastructure:** compute (physical/virtual, hypervisor, OS versions), storage (SAN/NAS, capacity, IOPS), network (topology, WAN, internet breakout, firewalls, load balancers), DR site.
- **Identity:** IdP (AD, Entra ID, Okta, Ping), MFA, privileged access, joiner/mover/leaver process.
- **Security and compliance:** frameworks, audit findings, data classification, encryption, key custody, SIEM, vulnerability management.
- **Data:** volumes, growth, residency, retention, analytics platforms, sensitive data.
- **Delivery:** source control, CI/CD, IaC adoption, environments, release cadence.
- **Operations:** monitoring, logging, ITSM, incident process, on-call, runbooks, MSPs, SLAs.
- **Financial:** current run cost by category, contracts and renewal dates, cost allocation model.

### Requirements capture
- **Functional requirements (FR):** "The system shall ..." with an ID, priority (MoSCoW) and source.
- **Non-functional requirements (NFR):** make them measurable. Bad: "highly available". Good: "99.95% monthly availability for the checkout API measured at the load balancer; RTO 1 h, RPO 5 min".
  NFR categories: availability, scalability, performance/latency, security, compliance, data residency, maintainability, operability, observability, portability, cost, sustainability.
- **Constraints:** non-negotiable facts (mandated cloud, budget cap, deadline, existing contract).
- **Assumptions:** beliefs you proceed on; each has an owner and a validation date.
- **Dependencies:** other projects, vendors, teams, procurement, network circuits (lead times for dedicated circuits are often weeks to months; confirm with the carrier).

Registers use `templates/risk-register.md` (which also contains assumption, constraint, issue and dependency registers).

### Scope definition
In scope, out of scope, deliverables, acceptance criteria, stakeholders (RACI), and the decisions required from the client.

## 3. Phase 2: Current-state assessment

Assess each domain on evidence, not impressions. Use `templates/assessment-template.md`.

### Maturity scale (use consistently)
| Level | Name | Description |
|---|---|---|
| 1 | Initial | Ad hoc, manual, person-dependent |
| 2 | Repeatable | Some standards, inconsistent application |
| 3 | Defined | Documented standards applied across most teams |
| 4 | Managed | Measured, automated, enforced by policy |
| 5 | Optimizing | Continuous improvement driven by data |

### Domains and what to look for
| Domain | Evidence to collect | Common findings |
|---|---|---|
| Infrastructure | Inventory, utilization, age, support status | End-of-life OS/hypervisors, low utilization, no capacity data |
| Applications | Portfolio, dependencies, criticality | Unknown dependencies, unsupported runtimes, shared databases |
| Networking | Topology, IP plan, routing, egress | Overlapping CIDRs, flat networks, single circuits |
| Security | Policies, findings, tooling | Long-lived keys, broad admin rights, no central logging |
| Identity | IdP, MFA coverage, privileged access | Local accounts, no PAM, shared credentials |
| Data | Classification, backups, residency | Untested restores, unknown sensitive data locations |
| CI/CD | Pipelines, IaC coverage | Manual deploys, click-ops drift, secrets in pipelines |
| Monitoring and ops | Tooling, alerting, runbooks, on-call | Alert noise, no SLOs, tribal knowledge |
| Governance | Policies, ARB, tagging | No ownership tags, exceptions not tracked |
| Cost | Bills, allocation, commitments | No allocation, idle resources, unmanaged commitments |
| Technical debt | Known issues, workarounds | Deferred upgrades, bespoke scripts nobody owns |

Outputs: current-state diagram, maturity heatmap per domain, technical-debt register (item, impact, risk, effort, owner), gap analysis (current vs target per domain), prioritized recommendations.

## 4. Phase 3: Target-state architecture

1. Write **architecture principles** first (5 to 10). Each: statement, rationale, implications. Examples: "Managed services first", "Everything as code", "Identity is the perimeter", "Design for failure", "Cost is a design metric".
2. Decide the big structural choices with the decision format (SKILL.md section 5). Typical decision list:
   - Provider choice; single vs multi-cloud (`multi-cloud-decision.md`).
   - Cloud-native vs hybrid; what stays on-prem and why.
   - Compute model per workload: serverless, containers (managed or Kubernetes), VMs.
   - Managed vs self-managed for databases, Kafka, Kubernetes, observability.
   - Network topology: hub-spoke vs mesh vs provider WAN service; centralized vs distributed egress and inspection.
   - Tenancy: shared vs isolated infrastructure per environment, team, customer.
   - Identity model, security controls, operational model.
3. Produce HLD (context, containers, key flows, boundaries), then LLD (subnets, IAM, sizing, configs) as needed.
4. Produce a **technology selection matrix**: weighted criteria scored 1 to 5, weights agreed with the client, with notes. Weighted scores support a decision but do not replace the narrative reason.
5. Record ADRs for decisions that are costly to reverse.

## 5. Phase 4: Architecture validation

Validate against each quality attribute and record the evidence.

| Attribute | Validation questions |
|---|---|
| Availability | What fails if one AZ, one region, one dependency, one credential fails? What is the composite availability of serial dependencies? |
| Scalability | What is the scaling unit? What is the first bottleneck (DB connections, quotas, IP space, NAT ports)? |
| Reliability | Retries with backoff and jitter, idempotency, timeouts, circuit breakers, bulkheads? |
| Performance | Latency budget per hop, caching, data locality? |
| Security | STRIDE per trust boundary; blast radius of a compromised workload identity? |
| Compliance | Control mapping complete? Evidence collection automated? |
| Maintainability | Upgrade path for every component, including Kubernetes and DB major versions? |
| Operability | Who is on call, what dashboards, which runbooks? |
| Cost | Cost per unit of business value; what grows linearly with traffic? |
| DR/BC | RTO/RPO achievable and tested? Backups isolated from production credentials? |

**Composite availability:** serial dependencies multiply (two 99.9% components in series give about 99.8%); redundant parallel components improve it only if failures are independent. Show the arithmetic.

**Failure mode table:** component, failure mode, detection, impact, mitigation, residual risk.

**Service quotas:** list quotas that the design could hit and the plan to raise them. Do not state default quota values from memory; check the provider's quota documentation or console.

Provide an alternative design where the main design has a significant weakness that the client might rather accept differently (for example cheaper single-region with longer RTO).

## 6. Phase 5: Implementation planning

Use `templates/implementation-roadmap.md`.
- **WBS:** workstreams (foundation, network, security, platform, migration waves, operations readiness), then work packages with deliverables.
- **Phases:** typically Mobilize, Foundation, Pilot, Scale (waves), Optimize, Handover. Each phase has entry and exit criteria.
- **Dependencies and critical path:** circuits, procurement, IdP integration, security approvals, firewall rule changes, data sync, freeze windows.
- **Resources:** roles and FTE ranges per phase (platform engineer, network engineer, security engineer, SRE, migration engineer, app SMEs, PM).
- **Testing strategy:** IaC tests, policy tests, integration, performance, DR test, security testing, UAT, cutover rehearsals.
- **Rollback strategy:** per change or migration wave, with the decision point and the time limit for rollback.
- **Operational handover:** runbooks, training, hypercare period, support model, acceptance.

## 7. Phase 6: Implementation artifacts

Read `devsecops.md` and `kubernetes.md`. Deliver code in a coherent repository layout with a README, not as loose snippets. Label maturity. Run `scripts/validate_artifacts.py` where possible.

## 8. Phase 7: Documentation and delivery

Read `documentation-standards.md`. Typical delivery pack: executive summary (1 page), architecture document (HLD), LLD, security design, deployment guide, operations guide, DR/BCP plan, runbooks, troubleshooting guide, cost estimate, risk assessment, final recommendations, executive deck.

## 9. Architecture review method

Use this when the user gives an existing architecture (diagram, description, IaC) to review.

1. **Restate** the architecture in your own words and a diagram; list what you could not determine.
2. **Assess** against the provider Well-Architected / Architecture Framework pillars: operational excellence, security, reliability, performance efficiency, cost optimization, sustainability (AWS and Azure have equivalent pillar sets; Google Cloud's framework adds system design and covers the same themes; confirm current pillar names in the official docs).
3. **Findings** in a table: ID, pillar, finding, evidence, impact, likelihood, severity (Critical/High/Medium/Low), recommendation, effort (S/M/L).
   - Critical: active exposure or likely data loss/outage (public data store, no backups, admin keys in code).
   - High: significant risk under plausible conditions (single AZ for a tier-1 system, no MFA for admins).
   - Medium: weakens posture or efficiency (no tagging, manual deploys).
   - Low: hygiene and optimization.
4. **Prioritized remediation roadmap:** Now (0 to 30 days: critical and quick wins), Next (30 to 90 days: high), Later (90+ days: structural changes). Each item has an owner role and a success measure.
5. **What is good**: note strengths so the client keeps them.

## 10. Estimation rules

- Always ranges (low / likely / high) with the assumptions that drive the spread.
- Separate effort (person-days) from duration (calendar time); duration depends on team size, dependencies and approvals.
- Add explicit contingency for unknowns rather than padding silently.
- Flag the top three assumptions that would change the estimate most.
- Never present an estimate as a quote or commitment.

## 11. Challenging the brief: common anti-patterns

| Brief says | Probe | Often better |
|---|---|---|
| "We need multi-cloud" | For what? Regulatory exit plan, best-of-breed service, M&A, negotiating leverage? | One primary cloud with a documented exit strategy; portable layers only where they pay off |
| "Put it on Kubernetes" | How many services, what team size, what ops maturity? | Managed containers (ECS/Fargate, Cloud Run, Container Apps) or serverless for small estates |
| "Microservices" | Team topology and deployment independence needs? | A modular monolith until team or scaling boundaries demand splitting |
| "Lift and shift everything" | Licensing, latency, end-of-life OS, cost after migration? | Rehost the bulk, but retire/replace/refactor where the business case holds |
| "Active-active multi-region" | Is the RTO/RPO really near zero? Data consistency model? | Multi-AZ with warm standby or pilot light in a second region |
| "Zero downtime, zero data loss, minimal cost" | Which wins when they conflict? | Make the trade-off explicit with options and costs |
| "Move to cloud to save money" | Current utilization, licensing, staff cost, egress? | Build a TCO with ranges; savings usually come from rightsizing and modernization, not from moving alone |
