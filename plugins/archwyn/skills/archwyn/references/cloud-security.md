# Cloud Security Architecture

Zero Trust, IAM, encryption, keys and secrets, posture management, threat modelling, vulnerability management, compliance, incident response, SIEM/SOAR, and security assessments.

## Contents
1. Security architecture principles
2. Zero Trust
3. Identity and access architecture
4. Data protection: encryption, keys and secrets
5. Detective controls, posture management and logging
6. Threat modelling
7. Vulnerability management
8. Compliance architecture and framework mapping
9. Incident response, SIEM and SOAR
10. Security assessment method
11. Security baseline checklist

---

## 1. Security architecture principles

- **Identity is the primary perimeter;** network controls are a second layer.
- **Least privilege and just-in-time** for humans; scoped, federated, short-lived credentials for workloads.
- **Secure by default:** encryption, logging and private access on by default, enforced by policy.
- **Defence in depth:** preventive (policies, SCPs), detective (posture, threat detection), responsive (automation, IR).
- **Assume breach:** limit blast radius (account/subscription/project isolation, segmentation), detect fast, recover from immutable backups.
- **Shared responsibility:** state which controls the provider handles and which the client must implement for each service model (IaaS, PaaS, SaaS).
- **Everything auditable:** immutable, centralized audit logs with retention that meets compliance.

## 2. Zero Trust

Reference models: NIST SP 800-207 (Zero Trust Architecture) and CISA Zero Trust Maturity Model (pillars: identity, devices, networks, applications and workloads, data; cross-cutting visibility and analytics, automation and orchestration, governance).

Practical controls:
| Pillar | Controls |
|---|---|
| Identity | Central IdP, phishing-resistant MFA, conditional/risk-based access, PIM/JIT, no shared accounts |
| Devices | Device compliance checks in access decisions, EDR |
| Network | Micro-segmentation, private access to apps (identity-aware proxies: IAP, Entra Private Access/App Proxy, AWS Verified Access), no flat networks, encrypted traffic |
| Workloads | Workload identity, mTLS, signed images, admission control, runtime protection |
| Data | Classification, encryption, DLP, access logging, data perimeters |

## 3. Identity and access architecture

- **Workforce:** single IdP, federation to each cloud (IAM Identity Center, Entra ID, Cloud Identity/Workforce Identity Federation), SCIM provisioning, group-based role assignment, access reviews.
- **Privileged access management:** JIT elevation (Entra PIM, AWS temporary elevated access patterns, GCP PAM), approval workflows, session recording for critical systems, break-glass accounts with monitoring.
- **Workload identity:** IAM roles / managed identities / service accounts; federation for CI/CD (OIDC) and cross-cloud; no static keys. Rotate any unavoidable secrets automatically.
- **Least privilege process:** start with scoped roles, use access analysis (IAM Access Analyzer, Entra permissions reports, GCP IAM Recommender) to remove unused permissions, review quarterly.
- **Guardrails:** organization policies that deny dangerous actions irrespective of IAM grants (SCPs/RCPs, Azure Policy deny, GCP Org Policy and IAM deny).
- **Identity federation patterns:** SAML 2.0 and OIDC for users; OIDC/workload identity federation for machines; avoid cross-cloud long-lived keys.

## 4. Data protection: encryption, keys and secrets

- **Encryption at rest:** default provider encryption is on for most services; use customer-managed keys (CMK/CMEK) when regulation, key separation or crypto-shredding requires it. Know the trade-off: more control, more operational responsibility (key rotation, availability, access policies).
- **Key hierarchy:** keys per environment and data classification; separate key administrators from key users; key policies deny deletion except by a restricted role; scheduled deletion windows; multi-region keys only when needed.
- **HSM options:** cloud KMS (FIPS 140 validated modules; check current validation level per provider), dedicated/managed HSM, external key management (hold-your-own-key) for sovereignty needs.
- **Encryption in transit:** TLS 1.2+ everywhere (prefer TLS 1.3), mTLS for service-to-service in sensitive environments, encryption on private circuits where required (MACsec/IPsec).
- **Secrets management:** AWS Secrets Manager, Azure Key Vault, Google Secret Manager, HashiCorp Vault/OpenBao for multi-cloud. Rules: no secrets in code, images, IaC state or CI variables in plain text; dynamic/short-lived secrets where possible; rotation; access logging. In Kubernetes use External Secrets Operator or Secrets Store CSI Driver with the cloud secret store; encrypt etcd secrets with KMS.
- **Data classification and DLP:** classification scheme (Public, Internal, Confidential, Restricted), tooling (Macie, Purview, Sensitive Data Protection), data perimeter controls (VPC Service Controls, AWS data perimeter policies, Azure private endpoints + policy).

## 5. Detective controls, posture management and logging

- **CSPM:** Security Hub (CSPM), Defender for Cloud, Security Command Center; third-party CNAPP for multi-cloud (Wiz, Prisma Cloud, Orca, etc.; do not rank vendors without evidence).
- **Threat detection:** GuardDuty, Defender plans, SCC Event Threat Detection; runtime detection for containers (Falco, provider runtime agents).
- **Audit logging:** organization-wide CloudTrail / Azure Activity Log + Entra logs / Cloud Audit Logs (enable Data Access logs where needed) to a dedicated log account/subscription/project with immutability and restricted access.
- **Benchmarks:** CIS Benchmarks for each cloud, Kubernetes and OS; provider best-practice standards. Check which benchmark version the tooling implements.
- **Detection engineering:** map detections to MITRE ATT&CK (Cloud matrix); test with simulations.

## 6. Threat modelling

Method (STRIDE per element, per trust boundary):
1. Draw a data flow diagram with trust boundaries (internet, DMZ/edge, app tier, data tier, admin plane, CI/CD, third parties).
2. For each element and flow, consider: **S**poofing, **T**ampering, **R**epudiation, **I**nformation disclosure, **D**enial of service, **E**levation of privilege.
3. Rate risk (likelihood x impact) and define mitigations mapped to controls.
4. Pay special attention to: CI/CD pipeline (supply chain), management plane (cloud console/API credentials), cross-account trust, third-party integrations, data stores with public endpoints.

Output table: ID, element/flow, STRIDE category, threat, existing controls, risk, mitigation, owner.

Alternatives: PASTA for risk-centric business analysis, LINDDUN for privacy threats, attack trees for specific scenarios. For LLM applications, use the OWASP Top 10 for LLM Applications (see `data-ai-architecture.md`).

## 7. Vulnerability management

- Asset inventory first (you cannot patch what you don't know).
- Scanning: OS/hosts (Inspector, Defender for Servers, VM Manager, agent-based scanners), container images in registry and at runtime, IaC (Checkov, tfsec/Trivy, KICS), dependencies (SCA), DAST for web apps.
- Prioritize by exploitability and exposure, not CVSS alone: CISA KEV catalogue, EPSS scores, internet exposure, data sensitivity.
- SLAs by severity (set with the client; typical starting points: critical internet-facing within days, high within weeks). Don't state regulatory deadlines unless verified for that regime.
- Immutable infrastructure: patch by rebuilding images (golden AMIs/images, container rebuilds) rather than patching in place.

## 8. Compliance architecture and framework mapping

| Framework | What it is | Architecture implications |
|---|---|---|
| CIS Benchmarks | Prescriptive configuration baselines | Automate checks via CSPM; track deviations |
| NIST CSF 2.0 | Risk framework: Govern, Identify, Protect, Detect, Respond, Recover | Organize the security program and roadmap |
| NIST SP 800-53 Rev. 5 | Control catalogue (US federal, widely reused) | Control mapping for regulated/public sector; FedRAMP builds on it |
| ISO/IEC 27001:2022 | ISMS certification with Annex A controls (93 controls in 4 themes) | Policies, risk treatment, evidence |
| SOC 2 | AICPA Trust Services Criteria (security, availability, processing integrity, confidentiality, privacy) | Evidence of controls operating over time (Type II) |
| PCI DSS v4.0.x | Payment card data security | Scope reduction (tokenization, segmentation), MFA, logging, quarterly scans; v4.0 future-dated requirements became mandatory in 2025 |
| GDPR | EU personal data regulation | Lawful basis, data minimization, residency/transfer mechanisms, DPIAs, breach notification (72 hours to the authority where required), data subject rights |
| HIPAA | US health data | BAAs with providers, safeguards, audit controls |
| OWASP | ASVS, Top 10 (web), API Security Top 10, LLM Top 10 | Application security requirements and testing |

Approach:
1. Determine applicable frameworks and scope (which systems/data).
2. Use provider compliance artifacts (AWS Artifact, Microsoft Service Trust Portal, Google Compliance Reports Manager) for the provider's side.
3. Map controls to technical implementations (policy as code, configuration rules) and to evidence sources.
4. Automate evidence collection (Audit Manager, Defender regulatory compliance dashboard, SCC compliance, GRC tools).
5. Never claim a design is "compliant"; say it is "designed to support" the controls, with the residual organizational/process obligations listed. Compliance is attested by auditors.

## 9. Incident response, SIEM and SOAR

- Follow NIST SP 800-61 (incident handling lifecycle; Rev. 3 published 2025 aligns to CSF 2.0; verify current revision).
- Cloud IR prerequisites: centralized logs with retention; pre-provisioned forensic account/subscription/project; IR roles with break-glass access; playbooks for credential compromise, public data exposure, crypto-mining, ransomware, compromised CI/CD.
- Containment patterns: revoke sessions/keys, isolate instances (security group swap), snapshot for forensics, quarantine accounts with deny policies.
- SIEM: Sentinel, Google SecOps, Splunk, Elastic, Security Lake + analytics. Normalize to a schema (OCSF, ASIM, UDM). Define use cases and tune to reduce noise.
- SOAR: automate enrichment and low-risk containment; require human approval for destructive actions.
- Exercises: tabletop and technical simulations at least annually; post-incident reviews.

## 10. Security assessment method

1. Scope: accounts/subscriptions/projects, workloads, frameworks.
2. Collect: org structure, IAM configuration, policies, network topology, logging, CSPM findings, IaC, pipeline configs.
3. Assess domains: governance, identity, network, data protection, logging/monitoring, workload protection, vulnerability management, IR readiness, supply chain, resilience/backup.
4. Findings: severity (Critical/High/Medium/Low), evidence, affected resources, recommendation, effort.
5. Deliver a prioritized remediation roadmap (Now/Next/Later) and a maturity score per domain.
Use `templates/assessment-template.md`. Scan tooling outputs are evidence, not conclusions; validate false positives.

## 11. Security baseline checklist

- [ ] MFA everywhere; phishing-resistant for admins; no root/global admin daily use.
- [ ] Federation for humans and CI; zero long-lived access keys/service account keys.
- [ ] Org-level guardrails (region restriction, protect security services, deny public storage).
- [ ] Central immutable audit logs; threat detection and CSPM enabled org-wide including new accounts.
- [ ] Encryption at rest and in transit; CMK where required; secrets in a secret manager.
- [ ] Private endpoints for data services; no management ports exposed.
- [ ] WAF and DDoS protection for internet-facing apps.
- [ ] Vulnerability scanning for hosts, images, IaC and dependencies with SLAs.
- [ ] Backups immutable, cross-account/region, restores tested.
- [ ] IR playbooks and access tested.
- [ ] Supply chain: signed artifacts, SBOMs, pinned dependencies, protected branches.
