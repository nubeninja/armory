# archwyn skill

A principal cloud and enterprise architect. Designs, reviews, migrates, costs and presents architectures for AWS, Azure, GCP, hybrid, multi-cloud, on-premises and Kubernetes, and produces documents, IaC and editable PowerPoint decks.

- **Plugin:** [archwyn](../../README.md) · **Role:** architect · **Version:** 1.0.1
- **Install:** `/plugin install archwyn@armory` (after `/plugin marketplace add nubeninja/armory`), then `/archwyn:setup`

## When it triggers

Claude loads this skill on its own for any request to design, assess, compare, migrate, secure, cost, review or present a cloud or infrastructure architecture: landing zones, networking, hybrid connectivity, Kubernetes, DevSecOps, IaC, SRE, FinOps, data and AI platforms, HLD, LLD, ADRs, diagrams or decks. Short asks such as "design an AWS landing zone" or "make an architecture PPT" are enough.

## Slash commands

| Command | Arguments | What it does |
|---|---|---|
| `/archwyn:archwyn` | free text | Run the skill directly |
| `/archwyn:setup` | `[check\|install-deps]` | Check Python packages, the archsmith companion and optional tools |
| `/archwyn:design` | `[what to design]` | Discovery, options and one recommendation with trade-offs |
| `/archwyn:review` | `[path to files, or a description]` | Severity-rated findings, maturity scores and a remediation roadmap |
| `/archwyn:deck` | `[audience and topic] [output file]` | Editable executive PowerPoint deck |
| `/archwyn:diagram` | `[what to draw] [output path]` | draw.io through archsmith, or Mermaid, PlantUML and Structurizr |

## Inputs and outputs

- **Reads:** your brief, pasted descriptions, diagrams, IaC and manifests, and `project-context.md` for agreed decisions.
- **Writes:** architecture documents, HLD/LLD/ADRs from `templates/`, diagrams, IaC and pipeline examples, `.pptx` decks. Long output goes to files with a short summary in chat. Every fact is labelled Verified, Estimated or Assumed; prices are never quoted from memory.

## Folder contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Lead-consultant workflow, routing and output standards |
| `references/` | 20 specialist modules (AWS, Azure, GCP, networking, security, DevSecOps, Kubernetes, SRE, FinOps, data and AI, migration...), loaded only when needed |
| `templates/` | 9 deliverable skeletons: architecture document, HLD, LLD, ADR, assessment, migration plan, RAID register, roadmap, executive deck |
| `scripts/generate_pptx.py` | JSON/YAML spec to an editable consulting deck |
| `scripts/generate_architecture_diagrams.py` | One model to Mermaid, PlantUML, Structurizr DSL and a draw.io fallback |
| `scripts/validate_diagrams.py` | Static checks for diagram sources |
| `scripts/validate_artifacts.py` | Static checks for Terraform, Kubernetes, Dockerfiles, CI, Bicep, shell and secrets |

## Requirements

None for advisory output. Scripts need Python 3.9+, `python-pptx` and `PyYAML` (`pip install -r requirements.txt` in the plugin folder). Web access is recommended to verify prices and service facts.

## Works well with

- [archsmith](../../../archsmith/skills/archsmith/README.md) for draw.io diagrams with official AWS shapes.

## Limits

Point-in-time knowledge, so version-sensitive facts must be verified. No live cloud access unless you connect tools. Bundled validators are heuristic; run the real toolchain in CI. Compliance output says "designed to support"; auditors certify.
