---
name: appsec-review
description: Secure code review of PRs, diffs and codebases against OWASP Top 10:2025, ASVS 5.0 and the API Security Top 10, tracing untrusted input to dangerous sinks, with file and line findings and fixes. Use when the user asks for a security review or secure code review, or whether code or a PR is safe.
argument-hint: "[path, PR or base..head] [focus, e.g. auth, api, injection, uploads]"
metadata:
  version: "0.1.0"
  role: security
  lifecycle: build
---

# Application security review

Find the security flaws a skilled reviewer would block a merge for, prove each one from the code, and give a fix that fits the codebase. Quality beats quantity: every finding needs a file and line, the path untrusted data takes to get there, and why existing defences do not stop it.

## 1. Scope

1. Decide what is in scope: a PR or diff (`git diff <base>...HEAD`), a directory, or the whole service. For a diff, still read the surrounding code the change depends on: callers, middleware, models, config.
2. Identify languages, frameworks and their built-in protections (ORM parameterisation, template auto-escaping, CSRF middleware, auth decorators). A finding that the framework already prevents is not a finding.
3. Map the attack surface: HTTP routes, GraphQL resolvers, gRPC methods, message consumers, CLI and cron entry points, webhooks, file uploads, and admin endpoints. Note which require authentication.

## 2. Optional tools (read-only)

Run what is installed and say what was not available. Treat tool output as leads to verify, never as findings on their own.

```bash
semgrep scan --config auto --error .     # multi-language SAST
gitleaks detect --no-git --redact        # secrets in the working tree
osv-scanner scan -r .                    # known-vulnerable dependencies
```

Language extras: `bandit -r .` (Python), `gosec ./...` (Go), `npm audit --omit=dev` (Node), `brakeman` (Rails). Never run the application against production, never send traffic to third-party systems, and never run scanners that write to the repo.

## 3. Trace sources to sinks

For every entry point, follow untrusted data (request params, headers, cookies, bodies, file contents and names, message payloads, webhook bodies, data read back from storage that users wrote, LLM output) to sinks:

| Sink | Flaw |
|---|---|
| SQL, NoSQL, LDAP, ORM raw queries | Injection |
| Shell, `exec`, `subprocess`, `child_process` | Command injection |
| HTML, templates, `innerHTML`, `dangerouslySetInnerHTML` | XSS |
| File paths, archive extraction | Path traversal, zip slip |
| Outbound HTTP with user-controlled URL or host | SSRF |
| Deserialisers (`pickle`, Java serialisation, YAML `load`) | Remote code execution |
| Redirects | Open redirect |
| Object lookups by ID | Broken object-level authorization (IDOR) |
| Logs | Log injection, secret or PII leakage |

## 4. Checklist by OWASP Top 10:2025

| Category | What to check |
|---|---|
| A01 Broken Access Control | Object and function level checks on every handler, tenant scoping in queries, mass assignment of role or owner fields, CORS, SSRF (now part of A01) |
| A02 Security Misconfiguration | Debug modes, default credentials, permissive CORS, missing security headers, verbose errors, exposed admin routes |
| A03 Software Supply Chain Failures | Vulnerable or unmaintained dependencies actually used, unpinned versions, install scripts, typosquats, missing lockfile |
| A04 Cryptographic Failures | Home-made crypto, MD5 or SHA-1 for passwords, static IVs, ECB, `Math.random` for tokens, TLS verification disabled, keys in code |
| A05 Injection | The sink table above, plus template and expression injection |
| A06 Insecure Design | Missing rate limits on login, OTP and costly endpoints, business logic abuse (negative quantities, race conditions on balances) |
| A07 Authentication Failures | Password storage (Argon2id, scrypt or bcrypt), session fixation, JWT `alg` handling and signature checks, token lifetime and revocation, MFA bypass, account enumeration |
| A08 Software or Data Integrity Failures | Unsigned updates or webhooks, unsafe deserialisation, trusting client-side state |
| A09 Security Logging and Alerting Failures | Security events not logged (login, permission denied, admin actions), secrets or PII logged |
| A10 Mishandling of Exceptional Conditions | Fail-open error paths, swallowed exceptions in auth or payment code, stack traces returned to users, partial transactions |

For APIs, also apply the OWASP API Security Top 10 (BOLA, broken authentication, object property level authorization, unrestricted resource consumption, BFLA, sensitive business flows, SSRF, misconfiguration, inventory, unsafe consumption of third-party APIs). Load `references/sinks-by-language.md` for language-specific dangerous APIs and safe replacements.

When the user names an ASVS level (L1, L2, L3) or asks for verification, check the relevant ASVS 5.0 chapters and cite requirement IDs from the current standard on owasp.org rather than from memory.

## 5. Report

Start with a one-line verdict: **Block merge**, **Merge after fixes**, or **No security issues found in scope**. Then:

| Severity | Location (file:line) | Category | Finding and data path | Fix |
|---|---|---|---|---|

Severity: **Critical** (unauthenticated RCE, auth bypass, cross-tenant data access, leaked production secret), **High** (authenticated injection, stored XSS, SSRF to internal services, IDOR), **Medium** (reflected XSS with mitigations, weak crypto, missing rate limits), **Low** (hardening, headers, logging gaps). Give a corrected code snippet for every Critical and High finding, in the project's style.

End with: what was in scope, what was not reviewed, tools run and their status, and any finding you suspected but could not confirm (labelled as such).

## 6. Rules

- Read-only by default. Change code only when the user asks for fixes, and then keep each fix minimal and add or update a test where the project has tests.
- Never print secret values; give the location and say it must be rotated.
- Do not write working exploits or attack payloads beyond the minimum needed to explain the flaw.
- Do not report theoretical issues the code path cannot reach; say why a suspicious pattern is safe when you rule it out.
