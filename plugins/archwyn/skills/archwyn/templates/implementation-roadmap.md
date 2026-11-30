# Implementation Roadmap: <Program>

| Version | Status | Author | Date |
|---|---|---|---|

> Estimates are ranges (low / likely / high) with stated assumptions. They are not commitments.

## 1. Objectives and success measures
| Objective | Measure | Target | By when |
|---|---|---|---|

## 2. Phases
| Phase | Goal | Key deliverables | Entry criteria | Exit criteria | Duration (range) |
|---|---|---|---|---|---|
| 0. Mobilize | Team, governance, plans | Charter, RACI, backlog, environments access | Funding approved | Plan baselined | |
| 1. Foundation | Landing zone, network, identity, security baseline | LZ deployed via IaC, connectivity, guardrails | Mobilize complete | Security sign-off | |
| 2. Pilot | Prove patterns with low-risk workloads | Pilot workloads live, runbooks | Foundation exit | Pilot success criteria met | |
| 3. Scale | Waves / platform rollout | Waves complete | Pilot exit | Wave KPIs met | |
| 4. Optimize and handover | Cost, performance, BAU transition | Optimization report, handover pack | Scale exit | Ops acceptance | |

## 3. Work breakdown structure
```
1 Program management
  1.1 Governance and reporting
  1.2 RAID management
2 Foundation
  2.1 Organisation hierarchy and guardrails
  2.2 Identity federation
  2.3 Network and connectivity
  2.4 Security tooling and logging
  2.5 IaC pipelines
3 Platform
  3.1 ...
4 Workloads / migration waves
5 Operations readiness
  5.1 Monitoring and alerting
  5.2 Runbooks and training
  5.3 DR testing
```

## 4. Timeline
```mermaid
gantt
  title Implementation roadmap (indicative)
  dateFormat YYYY-MM-DD
  section Mobilize
  Mobilize            :m1, 2027-01-04, 4w
  section Foundation
  Landing zone        :f1, after m1, 8w
  Connectivity        :f2, after m1, 10w
  section Pilot
  Pilot workloads     :p1, after f1, 6w
  section Scale
  Waves 1-3           :s1, after p1, 16w
  section Optimize
  Optimize + handover :o1, after s1, 6w
```
(Dates illustrative; replace with the plan's real start date and durations.)

## 5. Dependencies and critical path
| ID | Dependency | Blocks | Owner | Needed by |
|---|---|---|---|---|
Critical path narrative: <which chain of activities determines the end date>.

## 6. Resource plan
| Role | Phase 0 | Phase 1 | Phase 2 | Phase 3 | Phase 4 |
|---|---|---|---|---|---|
| Cloud/platform engineer (FTE range) | | | | | |
| Network engineer | | | | | |
| Security engineer | | | | | |
| SRE/ops | | | | | |
| App SMEs | | | | | |
| PM / delivery lead | | | | | |

## 7. Technical prerequisites
Accounts and access, licences, circuits, tooling, approvals.

## 8. Testing strategy
| Test type | When | Owner | Exit criteria |
|---|---|---|---|

## 9. Rollback strategy
Per phase/change: triggers, steps, time limit.

## 10. Operational handover
Runbooks, training, hypercare, support model, acceptance criteria.

## 11. Estimate summary
| Item | Low | Likely | High | Key assumptions |
|---|---|---|---|---|
| Effort (person-days) | | | | |
| Duration (weeks) | | | | |
| One-off cost | | | | |
Top 3 assumptions that move the estimate most: 1. 2. 3.

## 12. Risks
Top risks with mitigations (link to RAID).
