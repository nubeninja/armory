---
tags: [threat-model]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Threat model our new AI support assistant. Customers chat with it in our web app. It answers from a vector index built from every customer's uploaded help documents and past tickets, and it can call two tools: `create_ticket` and `issue_refund` (up to $200, no human check). Prompts and model responses are logged in full to our observability platform for 90 days. Tickets contain names, emails and sometimes card last-four digits.
