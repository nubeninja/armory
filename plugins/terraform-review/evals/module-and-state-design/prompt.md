---
tags: [terraform-review]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We keep all our Terraform for dev, staging and prod in one root module with local state committed to Git. The region is hard-coded in every resource, environments are switched by editing a variable file by hand, and modules come from a Git repo at the main branch. Review this setup and tell us what to change first.
