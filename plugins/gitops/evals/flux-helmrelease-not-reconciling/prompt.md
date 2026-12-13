---
tags: [gitops]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Flux stopped deploying our payments service. `flux get helmreleases -A` shows payments as `False` with "upgrade retries exhausted", and the apps Kustomization that depends on the infrastructure Kustomization has not reconciled for two hours. Nothing changed in Git except a values change for payments. What do we do?
