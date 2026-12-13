---
tags: [container-hardening]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Our FastAPI service image is 1.4 GB. The Dockerfile starts from `python:3.12` (full), installs gcc and build headers to compile wheels, copies the whole repo including tests and .git, installs requirements without a lock file, and runs uvicorn as root. Make it smaller and safer.
