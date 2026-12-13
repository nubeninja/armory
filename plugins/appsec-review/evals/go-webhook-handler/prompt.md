---
tags: [appsec-review]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Review the security of our Go service's new payments webhook handler. It reads the JSON body, does not check any signature header, and marks the order paid. If parsing the order ID fails, it logs the error and still returns 200 and continues to mark 'the current order' paid. It also runs `exec.Command("sh", "-c", "notify " + payload.CustomerEmail)` to send a receipt.
