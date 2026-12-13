---
tags: [cicd-pipeline]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Harden our Dockerfile: it runs as root, uses node:latest and copies the whole repo into the image.
