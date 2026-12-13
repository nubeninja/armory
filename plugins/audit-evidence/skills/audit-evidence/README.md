# audit-evidence skill

Collects evidence an auditor can trust: system-generated, complete for the period, traceable to the command that produced it, and unchanged after collection. Gaps and exceptions are recorded, never papered over.

- **Plugin:** [audit-evidence](../../README.md) · **Role:** compliance · **Version:** 0.1.0
- **Install:** `/plugin install audit-evidence@armory`, or `/plugin install compliance-pack@armory`

## When it triggers

When you need to gather, organise or refresh audit evidence, answer an auditor's request list, or sample changes for an audit period. For example: "Pull the change management evidence for our SOC 2 period" or "Collect MFA and access evidence for the ISO audit".

## Slash commands

| Command | Arguments | What it does |
|---|---|---|
| `/audit-evidence:audit-evidence` | `[framework and period] [controls or areas]` | Run the skill directly |

## Inputs and outputs

- **Reads:** GitHub settings, PRs and reviews through `gh`, cloud configuration through read-only CLI calls, IaC and workflow files, and the control list from compliance-gap or your auditor.
- **Writes:** `evidence/<framework>-<period>/` with one folder per control, `INDEX.md` (artefact, command, time, period, hash) and `MISSING.md`, plus a summary of exceptions found. It asks before writing outside that folder.

## Folder contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Request, folder layout, collection rules, index and summary |
| `references/collectors.md` | Read-only commands for change management, access and MFA, logging, vulnerabilities, backups, encryption and incidents |
| `references/sampling.md` | Populations, typical sample sizes and reproducible sampling |

## Requirements

`gh` for GitHub evidence. Cloud CLIs (`aws`, `az`, `gcloud`) only for the accounts you want covered, with read-only credentials.

## Works well with

- [compliance-gap](../../../compliance-gap/skills/compliance-gap/README.md) to decide which controls need evidence and to fix the exceptions found.

## Limits

It never changes settings, fabricates or backdates records. Evidence held only in HR, training, ticketing or IdP consoles it cannot reach goes on the missing list for you to export.
