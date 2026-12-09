---
tags: [container-hardening]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Harden the Dockerfile for our Express API, which runs in Kubernetes. Today it:

- starts `FROM node:latest` in a single stage,
- takes the npm registry token as a build `ARG` and writes it into `.npmrc` before `npm install`,
- sets an `ENV` with our third-party API key,
- runs `COPY . .` with no `.dockerignore`, as root,
- ends with `CMD npm start` (shell form) and exposes port 80.

Write the hardened Dockerfile and anything else we should change.
