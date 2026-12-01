# <Engagement title>: Architecture Document

| Field | Value |
|---|---|
| Client / program | |
| Version / status | 0.1 Draft |
| Author(s) | |
| Reviewers | |
| Date | |
| Classification | Confidential |

> Adapt this structure. Delete sections that don't apply to the assignment rather than filling them with generic text. Label facts as Verified (source, date), Estimated (method) or Assumed.

## 1. Executive Summary
Situation, complication, recommendation (one sentence + 3 supporting points), value (ranges), cost and timeline (ranges), top risks, decisions required.

## 2. Business Context
Organisation, drivers, strategic goals, stakeholders and their concerns, success metrics.

## 3. Problem Statement
The specific problem or opportunity, its impact, and why it must be addressed now.

## 4. Requirements
### 4.1 Functional requirements
| ID | Requirement | Priority (MoSCoW) | Source |
|---|---|---|---|
### 4.2 Non-functional requirements
| ID | Category | Requirement (measurable) | Priority | Source |
|---|---|---|---|---|
### 4.3 Architecturally significant requirements
List the few requirements that drive the structure.

## 5. Assumptions
| ID | Assumption | Impact if wrong | Owner | Validate by |
|---|---|---|---|---|

## 6. Constraints
| ID | Constraint | Type (business/technical/regulatory/budget/time) | Implication |
|---|---|---|---|

## 7. Current-State Assessment
Current architecture diagram, maturity per domain (1 to 5), key issues, technical debt, gaps. Summary of `templates/assessment-template.md` if a full assessment was performed.

## 8. Architecture Principles
| Principle | Statement | Rationale | Implications |
|---|---|---|---|

## 9. Proposed Solution
Narrative of the recommended solution and how it meets the ASRs. Options considered and why the recommendation wins (decision format).

## 10. High-Level Architecture
C4 context and container diagrams (or infrastructure overview), main components and responsibilities, key flows.

## 11. Detailed Architecture
Component details, deployment architecture, data architecture, integration and APIs, sequence diagrams for critical flows. Link to LLD for configuration-level detail.

## 12. Technology Selection
Technology selection matrix (weighted criteria) and links to ADRs.
| Decision | Selected | Alternatives | Rationale | ADR |
|---|---|---|---|---|

## 13. Security Architecture
Identity and access, data protection (encryption, keys, secrets), network security, detective controls, threat model summary, compliance mapping, residual risks.

## 14. Networking Architecture
Topology, IP plan, routing, DNS, hybrid connectivity, ingress/egress, segmentation matrix.

## 15. DevOps and Deployment Strategy
Source control, CI/CD, IaC approach and repository layout, environments and promotion, deployment strategies, policy as code, supply chain security.

## 16. Observability and Operations
SLOs, telemetry architecture, dashboards and alerts, incident process, operating model and RACI, runbooks.

## 17. High Availability and Disaster Recovery
Availability design per tier, composite availability calculation, DR strategy, RTO/RPO per tier, backup design, DR test plan.
| Tier | Services | RTO | RPO | DR strategy | Test frequency |
|---|---|---|---|---|---|

## 18. FinOps and Cost Analysis
Cost model summary (monthly/annual, scenarios), price status and sources, exclusions, optimization levers, allocation and tagging model, unit economics.

## 19. Risks and Mitigations
| ID | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|

## 20. Implementation Roadmap
Phases, milestones, dependencies, critical path, resource plan, estimates as ranges. Link to `templates/implementation-roadmap.md`.

## 21. Recommendations
Numbered recommendations, each with rationale, priority and owner.

## 22. Open Questions
| # | Question | Why it matters | Owner | Needed by |
|---|---|---|---|---|

## Appendices
Glossary, references (with access dates), detailed cost model, ADR index, diagram sources.
