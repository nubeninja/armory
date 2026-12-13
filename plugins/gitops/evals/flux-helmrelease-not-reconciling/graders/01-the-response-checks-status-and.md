---
type: llm
focus: trace
weight: 1
---

The response checks status and events first (flux get, kubectl describe or flux events, helm history) before changing anything.
