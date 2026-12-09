---
tags: [gitops]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We run 12 microservices on EKS with dev, staging and prod clusters. Today engineers run helm upgrade by hand and keep a branch per environment. Design an Argo CD setup and repo structure for us, including how secrets and promotions should work.
