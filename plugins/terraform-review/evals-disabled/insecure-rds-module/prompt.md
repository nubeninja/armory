---
tags: [terraform-review]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We want to apply our new orders database stack to production tomorrow. Is it safe? Here is what the Terraform does:

- The AWS provider has no version constraint and there is no `required_version`.
- A network module is sourced from a Git repo at `?ref=main`.
- A security group allows TCP 5432 from 0.0.0.0/0.
- An `aws_db_instance` (Postgres) has `publicly_accessible = true`, `skip_final_snapshot = true`, and the master password written as a string literal in the .tf file.
- An `aws_iam_policy` for the app allows `Action = "*"` on `Resource = "*"`.

Review it and tell us what to change.
