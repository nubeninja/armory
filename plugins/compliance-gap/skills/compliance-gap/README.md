# compliance-gap skill

Answers "how far are we from SOC 2 or ISO 27001?" with a control-by-control gap register built from evidence, not guesses, and a remediation plan ordered by what an auditor would flag first.

- **Plugin:** [compliance-gap](../../README.md) · **Role:** compliance · **Version:** 0.1.0
- **Install:** `/plugin install compliance-gap@armory`, or `/plugin install compliance-pack@armory`

## When it triggers

When you ask whether you are ready for SOC 2 or ISO 27001, ask for a gap analysis, readiness assessment or control mapping, or ask which controls a system meets. For example: "We want SOC 2 Type 2 next year, where are the gaps?" or "Map this repo to ISO 27001 Annex A".

## Slash commands

| Command | Arguments | What it does |
|---|---|---|
| `/compliance-gap:compliance-gap` | `[soc2\|iso27001\|both] [scope]` | Run the skill directly |

## Inputs and outputs

- **Reads:** IaC, CI/CD workflows, branch protection and repo settings (read-only), Kubernetes manifests, policy documents in the repo, and your answers about scope.
- **Writes:** a summary with counts by status, a gap register (control, requirement, evidence, status, gap, remediation, priority), a remediation plan and the evidence list an auditor will ask for. It saves a file only when you ask.

## Folder contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Framing, evidence collection, control assessment, report format |
| `references/soc2.md` | Trust Services Criteria, Type 1 and Type 2, typical evidence and common exceptions |
| `references/iso27001.md` | Clauses 4 to 10, Annex A themes, controls evidenced from repos, common nonconformities |
| `references/control-crosswalk.md` | SOC 2 to ISO 27001 mapping by control area |
| `references/evidence-sources.md` | Read-only commands and grep patterns for evidence |

## Requirements

None. Optional: `gh` for repository settings, and read-only cloud CLIs if credentials are already configured.

## Works well with

- [audit-evidence](../../../audit-evidence/skills/audit-evidence/README.md) to collect the evidence the register asks for.
- [threat-model](../../../threat-model/skills/threat-model/README.md) as input to the risk assessment (SOC 2 CC3, ISO clause 6).
- [terraform-review](../../../terraform-review/skills/terraform-review/README.md) to fix IaC gaps.

## Limits

It does not certify or attest. Organisational controls (HR, training, vendor reviews, governance) need evidence outside the repo and are marked Not assessable from repo. Mappings are indicative; your auditor's interpretation wins.
