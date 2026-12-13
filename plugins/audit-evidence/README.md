# audit-evidence

Claude Code plugin with one skill that collects audit evidence for SOC 2 and ISO 27001. It runs read-only commands against GitHub, your cloud accounts and the repo, files each artefact by control ID with the command, timestamp, period and SHA-256 hash, and writes an index and a list of what is still missing.

```
/plugin marketplace add nubeninja/armory
/plugin install audit-evidence@armory
```

Part of [compliance-pack](../compliance-pack). Skill docs: [skills/audit-evidence](skills/audit-evidence/README.md).

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/flow-light.svg">
    <img src="docs/images/flow-light.svg" alt="Agree controls and period, collect full populations with read-only commands, redact and hash each artefact, draw samples, then write the index, the missing list and the exceptions found." width="880">
  </picture>
</p>

## Commands

| Command | What it does |
|---|---|
| `/audit-evidence:audit-evidence [framework and period] [controls or areas]` | Collect and index evidence for an audit period |

Evals live in `evals/` and run with `claude plugin eval plugins/audit-evidence`.
