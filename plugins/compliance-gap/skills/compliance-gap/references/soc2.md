# SOC 2 reference

SOC 2 reports are attestations by a CPA firm against the AICPA **2017 Trust Services Criteria (TSC)**, with revised points of focus published in 2022. Check aicpa-cima.com for newer revisions before an engagement.

- **Type 1:** controls are suitably designed at a point in time.
- **Type 2:** controls are designed and operated effectively over a period (commonly 3, 6 or 12 months). Evidence must show operation across the period, not just today.
- **Security (Common Criteria)** is always in scope. Availability (A), Confidentiality (C), Processing Integrity (PI) and Privacy (P) are added by choice.

## Common Criteria

| Series | Theme | What auditors usually test | Typical technical evidence |
|---|---|---|---|
| CC1 | Control environment | Governance, code of conduct, org chart, hiring and accountability | Mostly organisational |
| CC2 | Communication and information | Policies communicated, system description, external communication of commitments | Published policies, `SECURITY.md`, status page |
| CC3 | Risk assessment | Annual risk assessment including fraud and change | Risk register, threat models |
| CC4 | Monitoring activities | Ongoing evaluation of controls, deficiencies tracked | Control monitoring, internal audit tickets |
| CC5 | Control activities | Controls selected and deployed through policies and technology | Policy-as-code, CI gates |
| CC6.1 | Logical access security | Access restricted to authorised users, MFA, encryption of data at rest | IdP and SSO, MFA enforcement, IAM, KMS |
| CC6.2 | User registration and authorisation | Access granted with approval | Access request tickets, joiner process |
| CC6.3 | Access changes and removal | Role-based access, timely removal, periodic reviews | Leaver process, quarterly access reviews |
| CC6.6 | Boundary protection | Protection from threats outside the system boundary | Security groups, WAF, private endpoints |
| CC6.7 | Data transmission | Restricting and protecting data in transit | TLS settings, no public buckets |
| CC6.8 | Malicious software | Prevent or detect unauthorised software | Endpoint protection, image scanning, admission control |
| CC7.1 | Detect configuration and vulnerability issues | Vulnerability scanning, configuration monitoring | Dependabot, Trivy, CSPM findings |
| CC7.2 | Monitor for anomalies | Security monitoring and alerting | Audit logs, SIEM, alert rules |
| CC7.3 | Evaluate security events | Triage of events into incidents | On-call runbooks, tickets |
| CC7.4 | Incident response | Documented, tested incident response | IR plan, post-incident reviews |
| CC7.5 | Recovery from incidents | Restore and lessons learned | Recovery runbooks, retro actions |
| CC8.1 | Change management | Changes authorised, tested, approved and deployed in a controlled way | Branch protection, required reviews, CI tests, deploy approvals, no direct pushes to production |
| CC9.1 | Business disruption risk | Continuity planning | BCP, DR plan |
| CC9.2 | Vendor and business partner risk | Vendor assessments and contracts | Vendor inventory, SOC reports of subprocessors |

## Optional categories

| Criteria | Theme | Typical technical evidence |
|---|---|---|
| A1.1 | Capacity planning | Autoscaling, capacity alerts |
| A1.2 | Environmental protections, backup and recovery infrastructure | Backups, multi-AZ, cloud provider reports |
| A1.3 | Recovery plan testing | Restore test records |
| C1.1 | Identify and protect confidential information | Data classification, encryption, access restriction |
| C1.2 | Dispose of confidential information | Retention and deletion jobs, lifecycle rules |
| PI1.1 to PI1.5 | Processing integrity | Input validation, reconciliation, error handling, output checks |
| P1 to P8 | Privacy (notice, choice, collection, use, access, disclosure, quality, monitoring) | Privacy notice, consent records, DSAR process |

## Common exceptions in Type 2 reports

- Access reviews not performed every period, or leavers not removed on time.
- Changes merged without the required approval, or emergency changes without retro approval.
- Alerts configured but no evidence anyone responded.
- Backups configured but never restored in a test.
- New vendors onboarded without a review.
