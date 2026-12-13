---
tags: [cicd-pipeline]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Design an Azure Pipelines YAML setup for our .NET API. Today we have three separate pipelines that each rebuild the code for dev, test and prod, and they log in to Azure with a service principal secret. We want one pipeline, approvals before prod, and no secrets.
