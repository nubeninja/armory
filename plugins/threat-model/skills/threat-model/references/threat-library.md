# Threat library

Typical threats and mitigations to prompt the analysis. Use only what applies to the system in scope, and always tie a threat to a specific element or flow.

## Contents

1. STRIDE by category
2. Web and API
3. Cloud (AWS, Azure, GCP)
4. Kubernetes
5. CI/CD and supply chain
6. LLM and agent features
7. LINDDUN privacy threats

## 1. STRIDE by category

| Category | Property broken | Typical threats | Typical mitigations |
|---|---|---|---|
| Spoofing | Authentication | Stolen or replayed tokens, forged webhooks, weak service-to-service auth, credential stuffing | MFA, short-lived tokens, signed webhooks with timestamp checks, mTLS or workload identity, rate limits and lockout |
| Tampering | Integrity | Parameter tampering, unsigned artifacts, writable config or buckets, unvalidated messages on queues | Server-side validation, signed artifacts and images, least-privilege write access, message schemas and signatures |
| Repudiation | Non-repudiation | Admin actions without audit trail, logs editable by the actor, shared accounts | Append-only or write-once audit logs, per-user identities, time sync, log integrity |
| Information disclosure | Confidentiality | IDOR and cross-tenant reads, verbose errors, public storage, secrets in logs, unencrypted transport | Object-level authorization, tenant scoping in every query, private storage by default, log redaction, TLS everywhere |
| Denial of service | Availability | Unbounded uploads or queries, expensive endpoints, queue floods, cost exhaustion | Quotas and rate limits, pagination and size caps, timeouts, autoscaling limits, budget alerts |
| Elevation of privilege | Authorization | Missing function-level checks, role escalation via mass assignment, container escape, over-broad IAM | Deny by default, policy checks per action, allow-listed fields, non-root restricted pods, least-privilege roles |

## 2. Web and API

- Broken object-level and function-level authorization (OWASP API1 and API5); check every handler that takes an ID.
- Mass assignment of role, tenant or price fields.
- SSRF from URL fetchers, webhooks, PDF or image renderers (part of A01:2025 Broken Access Control).
- File upload: content-type spoofing, path traversal, malware, public URLs that never expire.
- Session handling: tokens in local storage, missing rotation on privilege change, long-lived refresh tokens.
- Webhooks in: missing signature verification or replay window. Webhooks out: SSRF and secret leakage.

## 3. Cloud

- Identity: long-lived access keys, wildcard IAM, cross-account trust without external ID or conditions, unused admin roles.
- Network: management ports open to the internet, public databases, missing private endpoints, flat VPCs.
- Data: public buckets or blobs, snapshots shared publicly, keys without rotation, backups in the same account as production.
- Detection: audit logging (CloudTrail, Activity Log, Cloud Audit Logs) disabled or not centralised, no alerting on root or break-glass use.

## 4. Kubernetes

- Namespace is not a security boundary on its own: shared nodes, cluster-scoped RBAC, missing NetworkPolicies.
- Privileged pods, hostPath, hostNetwork, added capabilities, writable root filesystems.
- Service account tokens mounted where not needed; RBAC that allows `secrets` get/list or `pods/exec`.
- Admission control gaps: unsigned images, `latest` tags, no Pod Security Admission `restricted` profile.

## 5. CI/CD and supply chain

- Pull request workflows with write tokens or secrets reachable from forks.
- Long-lived cloud keys in CI instead of OIDC federation.
- Unpinned actions, base images and dependencies; dependency confusion on internal package names.
- Build artifacts rebuilt per environment, so what was tested is not what runs.

## 6. LLM and agent features

- Direct prompt injection from users and indirect injection from retrieved documents, web pages, emails or tool output.
- Excessive agency: tools that write, send or pay without per-action authorization or human confirmation.
- Retrieval that ignores the caller's permissions or tenant.
- Sensitive data in prompts, traces and vendor logs; training or retention terms of the model provider.
- Model output passed to a shell, SQL, HTML or another tool without validation.

Mitigations: treat model output as untrusted input, enforce authorization in the tool layer (not the prompt), scope retrieval by the caller's identity, confirm high-impact actions, log tool calls, and red-team with known injection patterns.

## 7. LINDDUN privacy threats

| Threat | Question to ask |
|---|---|
| Linking | Can records about one person be joined across datasets or sessions? |
| Identifying | Can a person be singled out from "anonymous" data? |
| Non-repudiation | Is the person unable to deny an action when they should be able to (for example sensitive health choices)? |
| Detecting | Can someone infer that a person is in a dataset or uses the service? |
| Data disclosure | Is more personal data collected, kept or shared than needed? |
| Unawareness | Do people know what is collected and can they act on it? |
| Non-compliance | Does processing break the law, policy or consent given? |
