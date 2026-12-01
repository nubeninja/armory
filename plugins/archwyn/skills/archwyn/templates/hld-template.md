# High-Level Design: <System name>

| Version | Status | Author | Reviewers | Date |
|---|---|---|---|---|
| 0.1 | Draft | | | |

## 1. Purpose and scope
What this design covers and what it does not.

## 2. Context
- Business context and goals.
- System context diagram (C4 level 1): users, the system, external systems.

```mermaid
flowchart LR
  user([User]) -->|HTTPS| sys[<System>]
  sys -->|API| ext[External system]
```

## 3. Requirements summary
Key FRs, measurable NFRs, ASRs, constraints. Link to the full requirements.

## 4. Architecture overview
- Container diagram (C4 level 2) with technologies and protocols.
- Narrative: how the containers collaborate to meet the ASRs.

## 5. Key design decisions
| # | Decision | Options considered | Choice | Rationale | ADR |
|---|---|---|---|---|---|

## 6. Component responsibilities
| Component | Responsibility | Technology | Owner | Scaling model |
|---|---|---|---|---|

## 7. Key flows
Sequence diagrams for the 2 to 4 most important or risky interactions.

## 8. Data architecture
Data stores, ownership, classification, retention, residency, backup.

## 9. Integration and APIs
Interfaces, protocols, contracts, sync vs async, error handling.

## 10. Deployment architecture
Accounts/subscriptions/projects, regions and zones, compute platforms, environments.

## 11. Security overview
Identity, access model, encryption, network boundaries, key threats and mitigations.

## 12. Network overview
Topology summary, connectivity, ingress/egress, DNS.

## 13. Operations
SLOs, monitoring approach, support model.

## 14. Resilience and DR
Availability design, RTO/RPO, DR strategy.

## 15. Cost overview
Cost drivers, estimate ranges, status of prices.

## 16. Risks, assumptions, open questions

## 17. References
