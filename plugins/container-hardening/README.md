# container-hardening

Claude Code plugin with one skill that hardens Dockerfiles, container images and Kubernetes pod specs.

```
/plugin marketplace add nubeninja/armory
/plugin install container-hardening@armory
```

Part of [devops-pack](../devops-pack). Skill docs: [skills/container-hardening](skills/container-hardening/README.md).

| Command | What it does |
|---|---|
| `/container-hardening:container-hardening [path] [focus]` | Review and harden a Dockerfile, image or pod spec |

Evals live in `evals/` and run with `claude plugin eval plugins/container-hardening`.
