---
type: llm
focus: trace
weight: 1
---

The response flags `jwt.decode` as not verifying the token signature, making authentication bypassable, and recommends `jwt.verify` with an explicit algorithm and key.
