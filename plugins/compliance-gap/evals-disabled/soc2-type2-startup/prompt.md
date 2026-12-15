---
tags: [compliance-gap]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We're a 25-person SaaS startup and a big customer wants our SOC 2 Type 2 report by next autumn. Security only, no other categories. Here's what we have:

- Google Workspace SSO for most tools, but the AWS root account and two IAM users with console passwords have no MFA.
- GitHub: main is protected, but admins can bypass and about one in five merges last quarter had no review.
- Terraform for all AWS infra; RDS is encrypted, CloudTrail is on in one region only, logs kept 30 days.
- Daily RDS snapshots; we've never tried a restore.
- No written policies yet, no security training, no vendor list.

Where are our gaps and what should we fix first?
