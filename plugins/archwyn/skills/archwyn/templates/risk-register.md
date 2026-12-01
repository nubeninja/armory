# RAID Registers: <Engagement>

Risk, assumption, issue, dependency and constraint registers. Keep IDs stable; update status rather than deleting rows.

Scoring: Likelihood and Impact each 1 (Low) to 5 (Very high). Score = L x I. 15 to 25 High (red), 8 to 14 Medium (amber), 1 to 7 Low (green).

## Risk register
| ID | Risk (cause → event → effect) | Category | L | I | Score | Mitigation | Contingency | Owner | Status | Review date |
|---|---|---|---|---|---|---|---|---|---|---|
| R-001 | Dedicated circuit lead time exceeds plan → migration waves delayed → DC exit date missed | Schedule | 3 | 4 | 12 | Order circuits in Mobilize; VPN interim | Temporary VPN for pilot waves | Network lead | Open | |
| R-002 | | | | | | | | | | |

Categories: Technical, Security, Compliance, Schedule, Cost, Resource/skills, Vendor, Operational, Organisational.

## Assumption register
| ID | Assumption | Impact if false | Owner | Validation method | Due | Status |
|---|---|---|---|---|---|---|
| A-001 | Applications support the target OS versions | Replatform effort increases | App owners | Compatibility testing in pilot | | Open |

## Issue register
| ID | Issue | Impact | Priority | Owner | Action | Due | Status |
|---|---|---|---|---|---|---|---|

## Dependency register
| ID | Dependency | Type (internal/external) | Provider (team/vendor) | Needed by | Status | Impact if late |
|---|---|---|---|---|---|---|

## Constraint register
| ID | Constraint | Source | Implication |
|---|---|---|---|

## Decision log
| ID | Decision | Date | Decided by | ADR link |
|---|---|---|---|---|
