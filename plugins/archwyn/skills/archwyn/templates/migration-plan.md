# Migration Plan: <Source> to <Target>

| Version | Status | Author | Date |
|---|---|---|---|

## 1. Executive summary
Objective, scope (apps/servers/data volume), target platform, approach, timeline range, cost range, top risks, decisions needed.

## 2. Business case summary
Drivers, TCO summary (ranges, assumptions), benefits (hard and soft), deadline drivers (for example data center contract end).

## 3. Scope and portfolio disposition
| App | Owner | Criticality | Servers | Disposition (7 Rs) | Target service | Affinity group | Wave | Notes |
|---|---|---|---|---|---|---|---|---|

Summary counts by disposition.

## 4. Target landing zone and prerequisites
Landing zone readiness, network connectivity (circuits, bandwidth, lead times), identity integration, security controls, tooling, operating model.

## 5. Migration approach and patterns
Pattern per workload type, tooling per pattern, factory model and roles.

## 6. Wave plan
| Wave | Dates (range) | Apps | Pattern | Prerequisites | Cutover window | Go/no-go owner |
|---|---|---|---|---|---|---|
Pilot wave goals and success criteria.

## 7. Data migration plan
Volumes, transfer method, bandwidth calculation, replication approach, validation and reconciliation, cutover sequence.

## 8. Testing strategy
Functional, integration, performance, security, DR, UAT; environments; entry/exit criteria.

## 9. Cutover runbook outline
Timeline with checkpoints, roles, communications, smoke tests, rollback triggers and point of no return.

## 10. Rollback strategy
Per wave: conditions, steps, time limit, data reconciliation.

## 11. Operations handover and hypercare
Runbooks, monitoring, support model, hypercare duration, acceptance criteria.

## 12. Decommissioning
Source shutdown criteria, data retention/sanitization, licence and contract exits, asset disposal.

## 13. Timeline and resources
Phase plan with ranges; roles and FTE ranges per phase.

## 14. Risks, assumptions, dependencies (RAID)
Link to registers in `templates/risk-register.md`.

## 15. Governance and KPIs
Program board, cadence, KPIs (apps migrated vs plan, defects, rollbacks, cost vs forecast, decommissioned capacity).
