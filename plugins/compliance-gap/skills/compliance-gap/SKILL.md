---
name: compliance-gap
description: SOC 2 and ISO/IEC 27001:2022 gap analysis from repo, IaC, CI/CD and policy evidence: gap register, framework crosswalk and prioritised remediation plan. Use when the user asks about SOC 2, ISO 27001, PCI DSS, HIPAA or NIST CSF readiness, a compliance gap analysis, control mapping, or which controls a system meets.
argument-hint: "[soc2|iso27001|both] [scope: repo, service or path]"
metadata:
  version: "0.1.0"
  role: compliance
  lifecycle: plan
---

# Compliance gap analysis

Tell the user, control by control, what the evidence shows they meet, what is partial, what is missing, and what to fix first. Be exact about the source of every judgement: a file and line, a resource address, a document, or the user's answer. Never claim someone is "compliant" or "certification ready": only an auditor or certification body can say that.

## 1. Frame the assessment

1. Framework and type:
   - **SOC 2:** which Trust Services Categories are in scope (Security is always in; Availability, Confidentiality, Processing Integrity and Privacy are optional) and whether the target is a Type 1 (design at a point in time) or Type 2 (operating effectiveness over a period, usually 3 to 12 months).
   - **ISO/IEC 27001:2022:** the ISMS scope statement, and whether this is a first certification, surveillance or recertification. Clauses 4 to 10 are mandatory; Annex A controls apply through the Statement of Applicability.
2. System boundary: products, environments, cloud accounts, repos and teams in scope. Production is always in scope; say if non-production is excluded.
3. If the user asks for another framework (PCI DSS v4.0.1, HIPAA Security Rule, NIST CSF 2.0, CIS Controls v8.1, GDPR Article 32), say near the top of your answer that this skill's references cover SOC 2 and ISO 27001 today, so requirement numbers and mappings for that framework must be verified against the official text (or by the assessor, such as a PCI QSA). Then work from your knowledge of the official text and label those mappings as unverified.

## 2. Collect evidence (read-only)

Read what exists before asking. Typical technical evidence:

| Area | Where to look |
|---|---|
| Access control and MFA | IdP and SSO config, IAM policies and roles in IaC, Kubernetes RBAC, `CODEOWNERS` |
| Change management | Branch protection and required reviews, PR templates, CI checks, deploy approvals and environments |
| Encryption | Storage and database encryption settings, KMS keys and rotation, TLS config |
| Logging and monitoring | Cloud audit logs, log retention, alert rules, SIEM forwarding |
| Vulnerability management | Dependabot or Renovate, SAST and image scanning in CI, patch cadence |
| Backup and recovery | Backup policies, retention, cross-region or cross-account copies, restore tests |
| Secure development | SDLC docs, security reviews, threat models, secret scanning |
| Policies and people | `docs/`, `policies/`, `SECURITY.md`, handbooks, training records |

Many controls cannot be proven from a repo (HR screening, training completion, vendor reviews, board oversight, physical security). Mark those **Not assessable from repo** and list the evidence an auditor will ask for. Load `references/evidence-sources.md` for commands and file patterns.

## 3. Assess each control

Load the framework reference (`references/soc2.md`, `references/iso27001.md`) and walk every in-scope control:

- **Met:** design evidence exists and, for SOC 2 Type 2 or ISO operation, there are signs it runs (records, history, logs).
- **Partial:** some evidence, but a gap in coverage, consistency or proof of operation.
- **Gap:** required and no evidence found.
- **Not assessable from repo:** needs organisational evidence.
- **Not applicable:** only with a reason (for ISO, record it for the Statement of Applicability).

Use `references/control-crosswalk.md` so one piece of evidence counts for every framework it supports, and so remediation is planned once.

## 4. Report

1. **Summary:** scope, framework and type, counts by status, and the top five gaps in plain language.
2. **Gap register:**

| Control | Requirement (short) | Evidence (source) | Status | Gap | Remediation | Priority |
|---|---|---|---|---|---|---|

Priority: **P1** would likely produce an exception or nonconformity, or is a real security risk (no MFA on production, no change approval, no logging, no backups); **P2** weak or inconsistent; **P3** documentation or polish.

3. **Remediation plan:** P1 items first, each with a concrete action in this stack (for example the Terraform resource or GitHub setting to change), the evidence it will produce, and a suggested owner role.
4. **Evidence to prepare:** the list an auditor will request, which audit-evidence can collect.

Save the register as `compliance/<framework>-gap-<date>.md` only when the user asks for a file.

## 5. Rules

- Read-only. Never change cloud settings, IdP config or branch protection; propose the change.
- Quote framework identifiers exactly (for example `CC6.1`, `A.8.15`). Summaries are paraphrases; do not reproduce licensed standard text at length, and point the user to the official source for full wording.
- Framework versions change. Before relying on a version detail, check the issuing body's site (AICPA for SOC 2, ISO for 27001) and say what you checked.
- Never print secrets or personal data found while collecting evidence.
