# threat-model

Claude Code plugin with one skill that builds threat models: a data flow diagram with trust boundaries, STRIDE threats (and LINDDUN when personal data is involved), risk ratings, and a mitigation plan backed by evidence from your repo.

```
/plugin marketplace add nubeninja/armory
/plugin install threat-model@armory
```

Part of [security-pack](../security-pack). Skill docs: [skills/threat-model](skills/threat-model/README.md).

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/flow-light.svg">
    <img src="docs/images/flow-light.svg" alt="Scope the system from the repo, model elements and trust boundaries, find STRIDE and LINDDUN threats, rate likelihood and impact, then write a threat register with mitigations and evidence." width="880">
  </picture>
</p>

## Commands

| Command | What it does |
|---|---|
| `/threat-model:threat-model [system, feature or path] [focus]` | Build or update a threat model |

Evals live in `evals/` and run with `claude plugin eval plugins/threat-model`.
