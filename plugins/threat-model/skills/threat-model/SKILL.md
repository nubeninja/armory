---
name: threat-model
description: Builds threat models for apps, APIs, AI features, cloud and Kubernetes: data flow diagram, trust boundaries, STRIDE threats (LINDDUN for personal data), risk ratings and mitigations backed by repo evidence. Use when the user asks for a threat model, STRIDE or abuse-case analysis, attack surface review, or a security design review.
argument-hint: "[system, feature or path] [focus, e.g. api, privacy, cloud, llm]"
metadata:
  version: "0.1.0"
  role: security
  lifecycle: plan
---

# Threat model

Answer four questions for the system in scope: what are we building, what can go wrong, what are we doing about it, and did we do a good enough job. Ground every element, threat and control in something you read (a file and line, a manifest, a document) or mark it as an assumption.

## 1. Scope and facts

1. Agree the scope in one line: the system, feature or change, and what is out of scope.
2. Read before asking. Find entry points (routes, handlers, API specs, queues, cron jobs), identity (auth middleware, IdP config, IAM roles, service accounts), data stores, third-party calls, IaC (Terraform, Helm, Kubernetes manifests), CI/CD workflows and any ADRs or architecture docs.
3. Ask only for facts that change the model and cannot be read: who the users and admins are, data classification (personal, payment, health, secrets), tenancy model, internet exposure, and compliance scope. Otherwise state the assumption and continue.

## 2. Model the system

1. List elements with stable IDs: external entities `E1..`, processes `P1..`, data stores `D1..`, data flows `F1..` (source, destination, protocol, data carried, authenticated or not).
2. Draw trust boundaries where privilege or control changes: internet to edge, edge to service, service to data, tenant to tenant, cloud account or VPC, cluster namespace, third party, CI/CD to production, human admin paths.
3. Draw the data flow diagram as a Mermaid `flowchart` with boundaries as `subgraph` blocks. If the user wants draw.io, hand the element list to archsmith (`/archsmith:diagram`) when it is installed.

## 3. Find threats

Walk every element and every flow that crosses a boundary. Apply the STRIDE categories that fit the element type:

| Element | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| External entity | x | | x | | | |
| Process | x | x | x | x | x | x |
| Data store | | x | x* | x | x | |
| Data flow | | x | | x | x | |

\*Repudiation applies to stores that hold audit logs.

- When personal data is in scope, also run LINDDUN (linking, identifying, non-repudiation, detecting, data disclosure, unawareness, non-compliance) on flows and stores that carry it.
- Always cover the paths teams forget: admin and support tooling, CI/CD and deploy credentials, backups and exports, webhooks, file uploads, tenant isolation, and secrets distribution.
- For LLM and agent features, cover direct and indirect prompt injection, excessive agency of tools, retrieval that crosses tenant or permission boundaries, sensitive data in prompts and logs, and output handled as trusted input.

Load `references/threat-library.md` for typical threats and mitigations per category and per platform.

## 4. Rate

Rate each threat on likelihood (1 to 3: needs insider and rare conditions, needs some skill or access, easy from the internet) and impact (1 to 3: minor, one tenant or limited data, many tenants, regulated data or full compromise). Risk = likelihood x impact: 6 to 9 **High**, 3 to 4 **Medium**, 1 to 2 **Low**. If the team already uses a method (OWASP Risk Rating, DREAD, FAIR), use theirs instead and say so.

## 5. Mitigate

For each threat give:

- **Existing controls** found in the repo, with evidence (file:line, resource address or document). Never mark a threat mitigated without evidence; write "not found" instead.
- **Mitigation** for the gap, specific to this stack, and the **status**: Mitigated, Partial, Open, or Accepted (only with a named owner's decision).
- Optional control references (OWASP ASVS, CIS, ISO 27001 Annex A, SOC 2 CC). When the user needs a compliance view, hand over to compliance-gap.

## 6. Output

Write the model in this order, as one Markdown document (save it to `docs/security/threat-model-<system>.md` only when the user asks for a file):

1. Scope, assumptions and out of scope.
2. Data flow diagram (Mermaid) and the element table.
3. Threat register:

| ID | Element or flow | STRIDE | Threat | L | I | Risk | Existing controls (evidence) | Mitigation | Status |
|---|---|---|---|---|---|---|---|---|---|

4. Top risks: the High items in plain language, with the first fix for each.
5. Open questions and what to verify.
6. When to revisit: new external integration, new data class, auth change, new tenant model, or every major release.

## 7. Rules

- Stay at design level. Do not write exploit code, payloads or step-by-step attack instructions; describe the weakness and the fix.
- Keep threats specific to this system. Drop generic threats that do not apply, and say which categories were checked and found not relevant.
- Never print secret values you come across; name the location and recommend rotation.
- Prefer fewer, well-evidenced threats over a long generic list. A useful model for one feature is usually 10 to 30 threats.
