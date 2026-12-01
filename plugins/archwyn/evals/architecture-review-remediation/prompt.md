---
tags: [archwyn]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Review this architecture: a single EC2 instance in a public subnet runs our Node.js API and MySQL on the same box, SSH open to 0.0.0.0/0, nightly backups to an S3 bucket in the same account, deploys via scp from a laptop, IAM user access keys in the app config. 40k daily users. Give me a prioritized remediation roadmap.
