---
tags: [appsec-review]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Please security review this PR to our Express invoice API before I merge it. The changes:

1. New route `GET /invoices/:id` loads the invoice with `db.query("SELECT * FROM invoices WHERE id = " + req.params.id)` and returns it. The route is behind our `requireLogin` middleware, but the handler never checks the invoice's `tenant_id` against the user's tenant.
2. `requireLogin` reads the bearer token with `jwt.decode(token)` and puts `decoded.userId` and `decoded.tenantId` on the request.
3. New route `POST /settings/logo` takes `{ url }` from the body, downloads the image with `axios.get(url)` and stores it.
4. Errors are returned to the client as `res.status(500).json({ error: err.stack })`.
