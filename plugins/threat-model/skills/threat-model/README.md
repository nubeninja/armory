# threat-model skill

Builds a threat model for an application, API, AI feature, cloud or Kubernetes system: what you are building, what can go wrong, what you are doing about it, and what is still open. Every control it credits comes with evidence from the repo.

- **Plugin:** [threat-model](../../README.md) · **Role:** security · **Version:** 0.1.0
- **Install:** `/plugin install threat-model@armory`, or `/plugin install security-pack@armory`

## When it triggers

When you ask for a threat model, a STRIDE or abuse-case analysis, an attack surface review, or a security design review. For example: "Threat model the new payments webhook" or "What can go wrong with our RAG support bot?"

## Slash commands

| Command | Arguments | What it does |
|---|---|---|
| `/threat-model:threat-model` | `[system, feature or path] [focus]` | Run the skill directly |

## Inputs and outputs

- **Reads:** routes and handlers, API specs, auth and IAM config, IaC, Kubernetes manifests, CI/CD workflows, ADRs and architecture docs.
- **Writes:** scope and assumptions, a Mermaid data flow diagram with trust boundaries, an element table, a threat register (STRIDE, likelihood, impact, risk, existing controls with evidence, mitigation, status), top risks and open questions. It saves a file only when you ask.

## Folder contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Method: scope, model, threats, rating, mitigation, output format |
| `references/threat-library.md` | Typical threats and mitigations by STRIDE category, platform, CI/CD, LLM features and LINDDUN |

## Requirements

None.

## Works well with

- [archsmith](../../../archsmith/skills/archsmith/README.md) to turn the data flow into a draw.io diagram.
- [appsec-review](../../../appsec-review/skills/appsec-review/README.md) to check the code behind each mitigation.
- [compliance-gap](../../../compliance-gap/skills/compliance-gap/README.md) to map mitigations to SOC 2 or ISO 27001 controls.

## Limits

Design-level only: it does not write exploits or run attacks. Threats it cannot tie to the repo or your answers are marked as assumptions.
