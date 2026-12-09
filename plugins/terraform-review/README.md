# terraform-review

Claude Code plugin with one skill that reviews Terraform and OpenTofu code and plans before they are applied.

```
/plugin marketplace add nubeninja/armory
/plugin install terraform-review@armory
```

Part of [devops-pack](../devops-pack). Skill docs: [skills/terraform-review](skills/terraform-review/README.md).

| Command | What it does |
|---|---|
| `/terraform-review:terraform-review [path or plan.json] [focus]` | Review a module, change or plan and give a verdict |

Evals live in `evals/` and run with `claude plugin eval plugins/terraform-review`.
