# appsec-review skill

Secure code review that a reviewer can act on: each finding has a file and line, the path untrusted data takes to reach it, a severity and a fix in the project's style. Ends with a merge verdict.

- **Plugin:** [appsec-review](../../README.md) · **Role:** security · **Version:** 0.1.0
- **Install:** `/plugin install appsec-review@armory`, or `/plugin install security-pack@armory`

## When it triggers

When you ask for a security review or secure code review of a PR, diff, file or service, or ask whether code is safe. For example: "Security review this PR before merge" or "Check the upload handler for vulnerabilities".

## Slash commands

| Command | Arguments | What it does |
|---|---|---|
| `/appsec-review:appsec-review` | `[path, PR or base..head] [focus]` | Run the skill directly |

## Inputs and outputs

- **Reads:** source code, the diff and the code around it, framework config, dependency manifests and lockfiles, and output of any scanners you have installed.
- **Writes:** a verdict (Block merge, Merge after fixes, No security issues found in scope), a severity-ranked findings table with OWASP categories, corrected code for Critical and High findings, and a note of what was not reviewed. It changes code only when you ask for fixes.

## Folder contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Scope, optional tools, source-to-sink tracing, OWASP Top 10:2025 checklist, report format |
| `references/sinks-by-language.md` | Dangerous APIs and safe replacements for Python, Node, Java, Go, .NET, Ruby, PHP and front end |

## Requirements

None. Optional: `semgrep`, `gitleaks`, `osv-scanner`, and language tools such as `bandit` or `gosec`.

## Works well with

- [threat-model](../../../threat-model/skills/threat-model/README.md) to decide which flows deserve the deepest review.
- [cicd-pipeline](../../../cicd-pipeline/skills/cicd-pipeline/README.md) to run the same scanners on every PR.

## Limits

Static review only: it does not run attacks or dynamic scans. It cannot see runtime configuration that is not in the repo, and says so when a finding depends on it.
