# cicd-pipeline

Claude Code plugin with one skill that designs, writes and reviews secure CI/CD pipelines for GitHub Actions, GitLab CI and Azure Pipelines.

```
/plugin marketplace add nubeninja/armory
/plugin install cicd-pipeline@armory
```

Part of [devops-pack](../devops-pack). Skill docs: [skills/cicd-pipeline](skills/cicd-pipeline/README.md).

| Command | What it does |
|---|---|
| `/cicd-pipeline:cicd-pipeline [create\|review\|fix] [path or goal]` | Create, review or fix a pipeline |

Evals live in `evals/` and run with `claude plugin eval plugins/cicd-pipeline`.
