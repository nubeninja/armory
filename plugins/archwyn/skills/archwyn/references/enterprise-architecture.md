# Enterprise Architecture

Capability mapping, portfolio assessment, technology strategy, governance, principles, TOGAF and ArchiMate concepts, ADRs and lifecycle management.

## Contents
1. When EA matters in a cloud engagement
2. Business capability mapping
3. Application portfolio assessment
4. Technology strategy and roadmaps
5. Architecture principles and standards
6. Architecture governance
7. TOGAF and ArchiMate essentials
8. Architecture Decision Records
9. Technology lifecycle management
10. Landing zones as an EA concern

---

## 1. When EA matters in a cloud engagement

Cloud programs fail more often from governance, operating model and portfolio decisions than from technology. Bring EA thinking in when the request involves: multiple business units, a program of migrations, a landing zone, a technology standard, an architecture review board, M&A integration, or a multi-year roadmap.

## 2. Business capability mapping

A capability is *what* the business does (for example "Manage Customer Orders"), independent of org structure, process or system.

Method:
1. Build a 3-level capability map (L1: ~8 to 12 domains, L2: 5 to 10 each, L3 only where needed).
2. Heat-map each capability on: strategic importance, current performance, and technology fitness.
3. Map applications to capabilities to expose duplication (several apps per capability) and gaps (none).
4. Use the map to prioritize investment: high importance + low fitness = invest or modernize first.

Output format: a table (Capability, Level, Importance H/M/L, Performance H/M/L, Supporting apps, Notes) and optionally a nested diagram.

## 3. Application portfolio assessment

### TIME model (Gartner-style classification)
| Business value \ Technical fit | Low technical fit | High technical fit |
|---|---|---|
| High business value | **Migrate/Modernize** | **Invest** |
| Low business value | **Eliminate** | **Tolerate** |

### Assessment attributes per application
Business criticality, users, owner, business capability, technology stack and versions, support status, hosting, dependencies, data classification, compliance scope, RTO/RPO, licensing model, change frequency, technical debt, annual run cost (if known), cloud readiness, recommended disposition (7 Rs, see `migration-modernization.md`).

Collect inventory from CMDB, discovery tools (provider migration discovery services, network flow analysis), and owner interviews. Treat CMDB data as unverified until reconciled with discovery.

## 4. Technology strategy and roadmaps

A technology strategy connects business goals to technology choices and sequencing.

Structure:
1. Business drivers and goals (with measures).
2. Current state summary and key problems.
3. Target state vision and principles.
4. Strategic themes (for example "cloud-first for new workloads", "consolidate data platforms", "zero trust").
5. Roadmap: horizons (0 to 6 months, 6 to 18 months, 18 to 36 months) or phased, showing initiatives, dependencies and decision points.
6. Investment and benefits (ranges).
7. Risks and governance.

Roadmap visuals: swimlanes per theme, initiatives as bars, milestones as diamonds, dependencies as arrows. Use `templates/implementation-roadmap.md` and the `roadmap` slide type in `scripts/generate_pptx.py`.

## 5. Architecture principles and standards

Principle format:
- **Name:** short.
- **Statement:** one sentence.
- **Rationale:** why it benefits the business.
- **Implications:** what teams must do differently; costs.

Starter set (adapt; do not copy blindly):
| Principle | Statement |
|---|---|
| Business outcomes first | Technology decisions trace to a business goal or risk. |
| Managed services first | Use provider-managed services unless a stated requirement prevents it. |
| Everything as code | Infrastructure, policy, configuration and pipelines are versioned and reviewed. |
| Identity is the perimeter | Every access is authenticated, authorized and logged; no implicit network trust. |
| Secure by default | Encryption, logging and least privilege are on by default; exceptions are approved and expire. |
| Design for failure | Every component assumes dependencies fail; recovery is tested. |
| Cost is a design metric | Designs include a cost model and unit economics; resources are tagged for allocation. |
| Reuse before buy before build | Prefer existing platforms, then SaaS/managed, then custom build. |
| Data is an asset | Data has an owner, classification and lifecycle. |
| Portability where it pays | Use open standards at layers where exit risk is material; accept provider services elsewhere. |

Standards are specific and enforceable (for example "All production workloads in at least two AZs", "Terraform >= pinned version range, remote state in the central backend"). Enforce standards with policy as code where possible.

## 6. Architecture governance

- **Architecture Review Board (ARB):** lightweight and fast. Review only decisions that are expensive to reverse or cross-cutting. Publish an SLA (for example decision within 5 business days). Provide pre-approved patterns so most teams don't need the ARB.
- **Guardrails over gates:** preventive controls (policies, SCPs, Azure Policy, GCP Organization Policy), detective controls (posture management, config rules), and paved roads (templates, golden paths).
- **Exception process:** time-bound, with risk owner and compensating controls, tracked in a register.
- **Architecture repository:** principles, standards, patterns, reference architectures, ADRs, roadmaps, all versioned.
- **Metrics:** % workloads on approved patterns, exception count and age, policy compliance rate, time to decision.

## 7. TOGAF and ArchiMate essentials

### TOGAF ADM phases (use as a vocabulary, not a bureaucracy)
Preliminary, A Architecture Vision, B Business Architecture, C Information Systems (Data and Application), D Technology, E Opportunities and Solutions, F Migration Planning, G Implementation Governance, H Architecture Change Management, with Requirements Management at the center.

Mapping to this skill's phases: Discovery is roughly Prelim + A; current/target states are B to D; validation and planning are E and F; delivery and governance are G and H.

Key TOGAF concepts: architecture building blocks vs solution building blocks, baseline vs target, gap analysis, transition architectures, stakeholder concerns and viewpoints, Architecture Repository, Enterprise Continuum. TOGAF is maintained by The Open Group; check the current edition (the TOGAF Standard, 10th Edition was published in 2022) before quoting specifics.

### ArchiMate layers and elements (core)
| Layer | Active structure | Behaviour | Passive |
|---|---|---|---|
| Business | Business actor, role | Business process, function, service | Business object |
| Application | Application component, interface | Application function, service | Data object |
| Technology | Node, device, system software, network | Technology service, function | Artifact |

Plus Strategy (capability, value stream, resource) and Implementation & Migration (work package, deliverable, plateau, gap). Relationships: composition, aggregation, assignment, realization, serving, access, triggering, flow, specialization, association.

If the user wants ArchiMate diagrams, produce them in a tool-neutral textual form (element list + relationships) or PlantUML's ArchiMate support; mention Archi as a free modelling tool.

## 8. Architecture Decision Records

Use `templates/adr-template.md` (MADR-style). An ADR captures context, decision drivers, options considered, decision, consequences (positive and negative), and status (Proposed, Accepted, Superseded by ADR-NNN, Deprecated). Keep ADRs short, immutable once accepted (supersede instead of editing), and stored with the code or in the architecture repository.

Write an ADR for: cloud provider choice, account/subscription/project structure, network topology, identity model, IaC tool, CI/CD platform, Kubernetes vs alternatives, database engine choices, observability stack, DR strategy, data residency approach.

## 9. Technology lifecycle management

- Maintain a **technology radar** or standards catalogue with states: Adopt, Trial, Assess, Hold (or Emerging, Standard, Contained, Retiring).
- Track vendor support dates for OS, databases, runtimes, Kubernetes versions, hypervisors and appliances. Do not quote end-of-support dates from memory; check the vendor lifecycle page (for example Microsoft Lifecycle, AWS and GCP deprecation notices, Kubernetes release page, vendor EOL announcements).
- Budget upgrades as recurring work, not projects. Managed Kubernetes and managed databases enforce upgrade cadences; plan for them.
- Watch licensing changes that alter strategy (for example the VMware licensing changes after Broadcom's acquisition, and HashiCorp's 2023 licence change to BSL that led to the OpenTofu fork). Verify current terms before advising.

## 10. Landing zones as an EA concern

A landing zone is the governed foundation that every workload lands on: hierarchy (accounts/subscriptions/projects), identity, network, security baseline, logging, policies, and the vending process that creates new environments. It encodes the operating model. Design questions:
- Who owns what (central platform, security, app teams)? Map to a RACI.
- Hierarchy organised by environment, business unit, compliance scope or a combination? Prefer grouping by policy need (production vs non-production, regulated vs not), since policy inheritance follows the hierarchy.
- Environment vending: self-service with guardrails (account factory, subscription vending, project factory).
- Shared services: network hub, DNS, identity, logging, security tooling, CI runners.
- Provider specifics: AWS (`aws-architecture.md`), Azure (`azure-architecture.md`), GCP (`gcp-architecture.md`).
