# appsec-review

Claude Code plugin with one skill for secure code review. It reviews pull requests, diffs and codebases against OWASP Top 10:2025, OWASP ASVS 5.0 and the OWASP API Security Top 10, traces untrusted input to dangerous sinks, and gives file and line findings with fixes.

```
/plugin marketplace add nubeninja/armory
/plugin install appsec-review@armory
```

Part of [security-pack](../security-pack). Skill docs: [skills/appsec-review](skills/appsec-review/README.md).

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/flow-light.svg">
    <img src="docs/images/flow-light.svg" alt="Scope the diff or service, run optional read-only scanners, trace untrusted input to sinks, walk the OWASP Top 10:2025 checklist, then give a verdict: block merge, merge after fixes, or no issues found." width="880">
  </picture>
</p>

## Commands

| Command | What it does |
|---|---|
| `/appsec-review:appsec-review [path, PR or base..head] [focus]` | Security review of a diff, directory or service |

Evals live in `evals/` and run with `claude plugin eval plugins/appsec-review`.
