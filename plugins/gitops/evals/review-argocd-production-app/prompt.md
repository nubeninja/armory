---
tags: [gitops]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Review the Argo CD Application we use for production checkout. It points at `targetRevision: HEAD` of the app repo, uses the `default` AppProject, has automated sync with `prune: true` and `selfHeal: true`, and the Helm values in the Application include the database password inline.
