---
tags: [compliance-gap]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Our Helm chart's pods get OOMKilled during peak hours. Review the container resource settings and the Dockerfile.
