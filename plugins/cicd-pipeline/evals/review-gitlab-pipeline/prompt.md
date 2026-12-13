---
tags: [cicd-pipeline]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Review our .gitlab-ci.yml before we copy it to ten more services. In summary: every job uses `image: docker:latest`; AWS access keys are stored as plain (unprotected, unmasked) CI/CD variables; a setup step runs `curl https://example.com/install.sh | bash`; the deploy job runs on every branch and pushes straight to production; and there is no test stage before deploy.
