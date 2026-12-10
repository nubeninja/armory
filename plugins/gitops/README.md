# gitops

Claude Code plugin with one skill that designs, reviews and debugs GitOps delivery with Argo CD or Flux.

```
/plugin marketplace add nubeninja/armory
/plugin install gitops@armory
```

Part of [devops-pack](../devops-pack). Skill docs: [skills/gitops](skills/gitops/README.md).

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/flow-light.svg">
    <img src="docs/images/flow-light.svg" alt="Git repo layout with overlays per environment, promotion by PR, Argo CD or Flux controller, the cluster, and a debug path from status and diff to controller logs." width="880">
  </picture>
</p>

## Commands

| Command | What it does |
|---|---|
| `/gitops:gitops [design\|review\|debug] [app, path or symptom]` | Design a GitOps setup, review a repo, or debug a sync |

Evals live in `evals/` and run with `claude plugin eval plugins/gitops`.
