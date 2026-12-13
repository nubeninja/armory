# compliance-gap

Claude Code plugin with one skill for compliance gap analysis. It maps your repo, IaC, pipelines and documents to SOC 2 and ISO/IEC 27001:2022 controls, marks each control Met, Partial, Gap or Not assessable from repo, and gives a prioritised remediation plan. A shared crosswalk lets one piece of evidence count for both frameworks.

```
/plugin marketplace add nubeninja/armory
/plugin install compliance-gap@armory
```

Part of [compliance-pack](../compliance-pack). Skill docs: [skills/compliance-gap](skills/compliance-gap/README.md).

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/flow-light.svg">
    <img src="docs/images/flow-light.svg" alt="Frame the framework and scope, collect read-only evidence, assess each control through the crosswalk, write a gap register, then a prioritised remediation plan." width="880">
  </picture>
</p>

## Commands

| Command | What it does |
|---|---|
| `/compliance-gap:compliance-gap [soc2\|iso27001\|both] [scope]` | Gap analysis and control mapping |

Frameworks covered today: SOC 2 (2017 Trust Services Criteria) and ISO/IEC 27001:2022. PCI DSS v4.0.1, HIPAA Security Rule, NIST CSF 2.0, CIS Controls v8.1 and GDPR Article 32 are planned for the next release.

Evals live in `evals/` and run with `claude plugin eval plugins/compliance-gap`.
