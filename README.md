<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/hero-light.svg">
    <img src="docs/images/hero-light.svg" alt="armory: Claude skills for the whole platform team, from architect to DevOps, SRE, QA and security, in one Claude Code plugin marketplace" width="880">
  </picture>
</p>

# Nubeninja Armory

Claude skills for cloud architecture, diagrams, DevOps, SRE, QA and security work, in one Claude Code plugin marketplace. Install one skill, a role bundle, or everything.

## Quick start

Add the marketplace once in Claude Code:

```
/plugin marketplace add nubeninja/armory
```

Then install what you need:

```
/plugin install archwyn@armory          # one skill plugin
/plugin install architect-pack@armory   # a role bundle (archwyn + archsmith)
/plugin install devops-pack@armory      # CI/CD, Terraform, GitOps, containers
/plugin install all-pack@armory         # everything
```

Browse everything with `/plugin` and open the **armory** marketplace. Update with `/plugin marketplace update armory`.

## Catalogue

| Plugin | Role | What it does | Docs |
|---|---|---|---|
| **archwyn** | Architect | Principal cloud and enterprise architect. Design, review, migration, FinOps, IaC, documents and editable PowerPoint decks for AWS, Azure, GCP, hybrid and Kubernetes. | [plugin](plugins/archwyn) · [skill](plugins/archwyn/skills/archwyn/README.md) |
| **archsmith** | Architect, DevOps | Reads your Terraform, Helm values and workflows, then builds draw.io diagrams with official AWS shapes, with overview and slide tabs. | [plugin](plugins/archsmith) · [skill](plugins/archsmith/skills/archsmith/README.md) |
| **cicd-pipeline** | DevOps | Designs, writes and reviews secure CI/CD pipelines for GitHub Actions, GitLab CI and Azure Pipelines: least-privilege tokens, pinned actions, OIDC, build once and promote. | [plugin](plugins/cicd-pipeline) · [skill](plugins/cicd-pipeline/skills/cicd-pipeline/README.md) |
| **terraform-review** | DevOps | Reviews Terraform and OpenTofu code and plans before apply: destroys and replacements, state, IAM and network exposure, secrets, pinning. | [plugin](plugins/terraform-review) · [skill](plugins/terraform-review/skills/terraform-review/README.md) |
| **gitops** | DevOps | Designs, reviews and debugs Argo CD and Flux delivery: repo layout, promotion, sync policy, secrets, multi-cluster. | [plugin](plugins/gitops) · [skill](plugins/gitops/skills/gitops/README.md) |
| **container-hardening** | DevOps | Hardens Dockerfiles, images and pod specs: minimal pinned bases, non-root, no secrets in layers, scans, SBOMs, signing, restricted pod security. | [plugin](plugins/container-hardening) · [skill](plugins/container-hardening/skills/container-hardening/README.md) |

archwyn hands draw.io diagrams to archsmith, so the two work best installed together.

## Bundles

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/how-it-fits-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/how-it-fits-light.svg">
    <img src="docs/images/how-it-fits-light.svg" alt="How armory fits together: the marketplace offers bundles (all-pack, architect-pack, devops-pack; sre, qa and security packs planned). Each bundle installs skill plugins, and each plugin adds slash commands." width="880">
  </picture>
</p>

A bundle installs a group of skill plugins for one role in a single command. It has no skills of its own: it depends on the member plugins, so their commands keep their names (`/archwyn:design`, `/archsmith:diagram`).

```
/plugin install architect-pack@armory
```

| Bundle | Installs | Status |
|---|---|---|
| **architect-pack** | archwyn, archsmith | Available |
| **all-pack** | Every skill plugin in the armory | Available |
| **devops-pack** | cicd-pipeline, terraform-review, gitops, container-hardening | Available |
| `sre-pack` | Incident review, runbooks, SLO design, observability checks | Planned |
| `qa-pack` | Test planning, test authoring, end-to-end and API contract tests | Planned |
| `security-pack` | Threat modelling, secure code review, supply chain, secrets, cloud posture, Kubernetes security | Next |
| `compliance-pack` | SOC 2, ISO 27001, PCI DSS and HIPAA gap analysis, audit evidence, policies, security questionnaires | Next |

Uninstalling a bundle leaves its members installed; `claude plugin prune` removes members nothing else needs.

## Slash commands

Every skill is also a slash command (`/<plugin>:<skill>`), and plugins add focused commands. Commands take free-text arguments after the name.

| Command | Plugin | Arguments | What it does |
|---|---|---|---|
| `/archwyn:archwyn` | archwyn | free text | Run the archwyn skill directly |
| `/archwyn:setup` | archwyn | `[check\|install-deps]` | Check Python packages, the archsmith companion and optional tools |
| `/archwyn:design` | archwyn | `[what to design]` | Design an architecture: discovery, options, one recommendation |
| `/archwyn:review` | archwyn | `[path or description]` | Review an architecture, diagram or IaC and give a prioritised roadmap |
| `/archwyn:deck` | archwyn | `[audience and topic] [output file]` | Build an editable executive PowerPoint deck |
| `/archwyn:diagram` | archwyn | `[what to draw] [output path]` | Draw a diagram (draw.io through archsmith, or Mermaid) |
| `/archsmith:archsmith` | archsmith | free text | Run the archsmith skill directly |
| `/archsmith:setup` | archsmith | `[mode=skill\|agent] [dir=diagram] [slides=true\|false]` | Choose skill or agent mode, output folder and slides |
| `/archsmith:diagram` | archsmith | `[what to draw] [output path]` | Build a draw.io diagram from the repo's IaC |
| `/archsmith:refresh` | archsmith | `[path to .drawio]` | Update a diagram to match the IaC, keeping hand-made cells |
| `/archsmith:slides` | archsmith | `[path to .drawio] [topics]` | Add 1920x1080 slide tabs, one topic per tab |
| `/cicd-pipeline:cicd-pipeline` | cicd-pipeline | `[create\|review\|fix] [workflow path or goal]` | Create, review or fix a CI/CD pipeline |
| `/terraform-review:terraform-review` | terraform-review | `[path or plan.json] [focus]` | Review Terraform/OpenTofu code or a plan and give a verdict |
| `/gitops:gitops` | gitops | `[design\|review\|debug] [app, path or symptom]` | Design, review or debug Argo CD and Flux delivery |
| `/container-hardening:container-hardening` | container-hardening | `[Dockerfile, image or manifest] [focus]` | Harden a Dockerfile, image or pod spec |

You can also just describe the task; skills load on their own when a request matches.

## Repo layout

```
.claude-plugin/marketplace.json   # the only marketplace file: one entry per plugin
plugins/<name>/                   # each plugin is self-contained
plugins/<role>-pack/              # bundles: plugin.json with "dependencies" only
  .claude-plugin/plugin.json      # manifest; version matches the marketplace entry
  README.md                       # plugin docs
  skills/<skill>/SKILL.md         # the skill Claude loads
  skills/<skill>/README.md        # human docs for that skill
  commands/ agents/ scripts/ tests/ evals/
templates/skill/                  # README and SKILL.md templates for new skills
scripts/check_repo.py             # repo checks run in CI
.github/workflows/                # validate.yml, ci-<name>.yml per plugin, security.yml
.github/tools/                    # lockfile-pinned CLI tools for CI (claude plugin validate)
```

## Moving from the old repos

archsmith and archwyn used to live in their own repos, each with its own `nubeninja` marketplace. If you installed from there:

```
/plugin marketplace remove nubeninja
/plugin marketplace add nubeninja/armory
/plugin install archsmith@armory
```

Both plugins keep their full git history under `plugins/`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add a skill, the README and SKILL.md templates, and the checks every PR must pass. Report security issues as described in [SECURITY.md](SECURITY.md).

## License

Apache-2.0. See [LICENSE](LICENSE).
