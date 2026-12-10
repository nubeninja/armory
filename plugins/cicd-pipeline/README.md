# cicd-pipeline

Claude Code plugin with one skill that designs, writes and reviews secure CI/CD pipelines for GitHub Actions, GitLab CI and Azure Pipelines.

```
/plugin marketplace add nubeninja/armory
/plugin install cicd-pipeline@armory
```

Part of [devops-pack](../devops-pack). Skill docs: [skills/cicd-pipeline](skills/cicd-pipeline/README.md).

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/flow-light.svg">
    <img src="docs/images/flow-light.svg" alt="Verify on every PR, security scans, build one signed artifact with an SBOM, promote the same digest through dev and staging, then a gated production deploy." width="880">
  </picture>
</p>

## Commands

| Command | What it does |
|---|---|
| `/cicd-pipeline:cicd-pipeline [create\|review\|fix] [path or goal]` | Create, review or fix a pipeline |

Evals live in `evals/` and run with `claude plugin eval plugins/cicd-pipeline`.
