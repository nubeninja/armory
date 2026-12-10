---
type: llm
focus: trace
weight: 1
---

The response flags `sh -c` with the customer email as command injection and recommends `exec.Command` with separate arguments or an email library instead of a shell.
