---
tags: [cicd-pipeline]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Write a GitHub Actions workflow for our Node service: run tests on every PR, build a container image on main, and deploy it to ECS in AWS when we push a v* tag. We currently store AWS keys in repo secrets.
