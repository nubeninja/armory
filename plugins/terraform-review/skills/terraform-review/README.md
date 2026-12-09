# terraform-review skill

Reviews Terraform and OpenTofu code, modules and plans before apply: blast radius, destroys and replacements, state safety, IAM and network exposure, secrets, version pinning and module design. Ends with a clear verdict.

- **Plugin:** [terraform-review](../../README.md) · **Role:** devops · **Version:** 0.1.0
- **Install:** `/plugin install terraform-review@armory`, or `/plugin install devops-pack@armory`

## When it triggers

When you ask to review a Terraform or OpenTofu change, PR, module or plan, ask whether a plan is safe to apply, or want IaC checked for security. For example: "Is this plan safe to apply to prod?" or "Review the network module in modules/vpc".

## Slash commands

| Command | Arguments | What it does |
|---|---|---|
| `/terraform-review:terraform-review` | `[path to module or plan.json] [focus]` | Run the skill directly |

## Inputs and outputs

- **Reads:** `.tf`, `.tfvars`, `.hcl`, `.terraform.lock.hcl`, a PR diff, and `plan.json` if you provide one.
- **Writes:** a verdict (Safe to apply, Apply after fixes, Do not apply), a severity-ranked findings table and corrected HCL for serious findings. It changes no files unless you ask.

## Folder contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Scope, read-only toolchain, plan reading, checklist, report format |
| `references/plan-triage.md` | jq queries for deletes, replacements, IAM changes and stateful resources |

## Requirements

None. Optional: `terraform` or `tofu`, `tflint`, `trivy` or `checkov`, `jq`.

## Works well with

- [cicd-pipeline](../../../cicd-pipeline/skills/cicd-pipeline/README.md) to run these checks on every PR.
- [archwyn](../../../archwyn/skills/archwyn/README.md) for the architecture behind the code.

## Limits

Never runs apply, destroy, import or state commands. Without a plan it cannot see replacements caused by provider behaviour, and it says so.
