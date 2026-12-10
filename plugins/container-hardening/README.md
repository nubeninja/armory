# container-hardening

Claude Code plugin with one skill that hardens Dockerfiles, container images and Kubernetes pod specs.

```
/plugin marketplace add nubeninja/armory
/plugin install container-hardening@armory
```

Part of [devops-pack](../devops-pack). Skill docs: [skills/container-hardening](skills/container-hardening/README.md).

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/flow-light.svg">
    <img src="docs/images/flow-light.svg" alt="Harden the Dockerfile, scan the image, add SBOM and signing, apply restricted pod settings, then report findings from Critical to Low with fixes." width="880">
  </picture>
</p>

## Commands

| Command | What it does |
|---|---|
| `/container-hardening:container-hardening [path] [focus]` | Review and harden a Dockerfile, image or pod spec |

Evals live in `evals/` and run with `claude plugin eval plugins/container-hardening`.
