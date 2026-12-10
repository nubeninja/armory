---
tags: [audit-evidence]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

For our ISO 27001 audit next week, gather evidence that we enforce MFA and keep audit logs in our production AWS account. The AWS CLI is configured with a read-only profile called `audit`. We also need to show our quarterly access reviews.
