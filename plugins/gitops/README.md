# gitops

Claude Code plugin with one skill that designs, reviews and debugs GitOps delivery with Argo CD or Flux.

```
/plugin marketplace add nubeninja/armory
/plugin install gitops@armory
```

Part of [devops-pack](../devops-pack). Skill docs: [skills/gitops](skills/gitops/README.md).

| Command | What it does |
|---|---|
| `/gitops:gitops [design\|review\|debug] [app, path or symptom]` | Design a GitOps setup, review a repo, or debug a sync |

Evals live in `evals/` and run with `claude plugin eval plugins/gitops`.
