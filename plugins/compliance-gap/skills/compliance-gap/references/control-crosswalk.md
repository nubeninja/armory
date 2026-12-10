# Control crosswalk

One row per control area, so a single piece of evidence or remediation counts for every framework. Batch 1 covers SOC 2 and ISO/IEC 27001:2022. Columns for PCI DSS v4.0.1, HIPAA Security Rule and NIST CSF 2.0 will be added in a later release; until then, map those from the official text and mark the mapping as unverified.

Mappings are indicative, not authoritative: auditors map to their own interpretation of the criteria.

| Area | SOC 2 | ISO 27001:2022 Annex A | Evidence that serves both |
|---|---|---|---|
| Security policy and roles | CC1.3, CC2.2, CC5.3 | A.5.1, A.5.2, clause 5 | Approved policy set, RACI |
| Risk assessment | CC3.1 to CC3.4 | Clause 6.1, 8.2, A.5.7 | Risk register, threat models |
| Asset inventory | CC6.1 | A.5.9 | Tagged cloud resources, service catalogue |
| Identity and SSO | CC6.1, CC6.2 | A.5.16, A.8.5 | IdP config, SSO enforcement |
| MFA | CC6.1 | A.8.5 | IdP MFA policy, cloud console MFA |
| Access provisioning and removal | CC6.2, CC6.3 | A.5.18 | Joiner and leaver tickets |
| Access reviews | CC6.3 | A.5.18 | Quarterly review records |
| Privileged access | CC6.1, CC6.3 | A.8.2 | Break-glass procedure, admin role list |
| Source code access | CC6.1, CC8.1 | A.8.4 | Repo permissions, `CODEOWNERS` |
| Change management | CC8.1 | A.8.32, A.8.25 | Branch protection, required reviews, CI checks, deploy approvals |
| Secure development | CC8.1 | A.8.25, A.8.26, A.8.28, A.8.29 | SAST, code review, security testing in CI |
| Environment separation | CC8.1 | A.8.31 | Separate accounts or projects |
| Vulnerability management | CC7.1 | A.8.8 | Dependency and image scanning, patch SLA records |
| Configuration management | CC7.1 | A.8.9 | IaC, drift detection, CSPM |
| Malware protection | CC6.8 | A.8.7 | Endpoint protection, image scanning |
| Network security | CC6.6 | A.8.20, A.8.22 | Security groups, private subnets, NetworkPolicies |
| Encryption at rest | CC6.1 | A.8.24 | KMS-encrypted storage and databases |
| Encryption in transit | CC6.7 | A.8.24 | TLS 1.2 or later, HSTS |
| Logging | CC7.2 | A.8.15 | Audit logs on, retention, central store |
| Monitoring and alerting | CC7.2, CC7.3 | A.8.16 | Alert rules, on-call evidence |
| Incident response | CC7.3, CC7.4, CC7.5 | A.5.24 to A.5.28 | IR plan, incident records, post-incident reviews |
| Backup and restore | A1.2, A1.3 | A.8.13 | Backup policy, restore test records |
| Business continuity | CC9.1, A1.3 | A.5.29, A.5.30 | BCP and DR plan, tests |
| Vendor management | CC9.2 | A.5.19 to A.5.22 | Vendor inventory, reviews, contracts |
| Cloud services | CC9.2 | A.5.23 | Cloud provider assurance reports, shared responsibility matrix |
| Data retention and deletion | C1.2 | A.8.10 | Lifecycle rules, deletion jobs |
| Data leakage prevention | C1.1 | A.8.12 | Secret scanning, egress controls |
| Awareness training | CC1.4, CC2.2 | A.6.3 | Training records |
| HR screening and leavers | CC1.4 | A.6.1, A.6.5 | HR records |
