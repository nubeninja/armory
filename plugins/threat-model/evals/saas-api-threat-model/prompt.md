---
tags: [threat-model]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We're launching a multi-tenant invoicing SaaS next month and need a threat model before the security review. The setup:

- A React single-page app talks to a REST API behind an API gateway. Users sign in with our IdP and the SPA keeps a JWT in local storage.
- The API runs on containers and reads and writes one shared Postgres database; every table has a `tenant_id` column.
- Customers upload invoice PDFs, which go to an object storage bucket and are served back through pre-signed URLs valid for 7 days.
- Stripe sends payment webhooks to `/webhooks/stripe`.
- Our support team uses an internal admin panel that can view any tenant's data.

Threat model this and tell us what to fix first.
