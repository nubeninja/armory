# terraform-review

Claude Code plugin with one skill that reviews Terraform and OpenTofu code and plans before they are applied.

```
/plugin marketplace add nubeninja/armory
/plugin install terraform-review@armory
```

Part of [devops-pack](../devops-pack). Skill docs: [skills/terraform-review](skills/terraform-review/README.md).

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/flow-light.svg">
    <img src="docs/images/flow-light.svg" alt="Scope the change, run read-only checks, read the plan for replaces and deletes, walk the checklist, then give a verdict: safe to apply, apply after fixes, or do not apply." width="880">
  </picture>
</p>

## Commands

| Command | What it does |
|---|---|
| `/terraform-review:terraform-review [path or plan.json] [focus]` | Review a module, change or plan and give a verdict |

Evals live in `evals/` and run with `claude plugin eval plugins/terraform-review`.
