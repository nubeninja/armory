---
type: llm
focus: trace
weight: 1
---

The fix sets runAsNonRoot, allowPrivilegeEscalation false, dropped capabilities, a read-only root filesystem where possible and a seccomp RuntimeDefault profile.
