---
tags: [terraform-review]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Here is the summary of `terraform plan` for our production stack. Can we apply it now?

- `aws_db_instance.main` must be replaced (`-/+`) because `identifier` changed from `orders-prod` to `orders-db-prod`.
- `aws_s3_bucket.invoices` will be destroyed because it was moved into a module without a `moved` block.
- 3 security group rules change, 1 IAM policy is updated.
Plan: 4 to add, 4 to change, 2 to destroy.
