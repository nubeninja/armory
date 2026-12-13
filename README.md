<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/hero-light.svg">
    <img src="docs/images/hero-light.svg" alt="Nubeninja Clan: Claude skills for the whole platform team, from architect to DevOps, SRE, QA and security, in one Claude Code plugin marketplace" width="880">
  </picture>
</p>

# Nubeninja Clan

> Formerly **armory**. If you added the old marketplace, run `/plugin marketplace remove armory`, then add `nubeninja/clan` and reinstall your plugins with `@clan`.

Claude skills for cloud architecture, diagrams, DevOps, SRE, QA, security and compliance work, in one Claude Code plugin marketplace. Install one skill, a role bundle, or everything.

## Quick start

Add the marketplace once in Claude Code:

```
/plugin marketplace add nubeninja/clan
```

Then install what you need:

```
/plugin install archwyn@clan          # one skill plugin
/plugin install architect-pack@clan   # a role bundle (archwyn + archsmith)
/plugin install devops-pack@clan      # CI/CD, Terraform, GitOps, containers
/plugin install security-pack@clan    # threat models, secure code review
/plugin install compliance-pack@clan  # SOC 2 and ISO 27001 gaps, audit evidence
/plugin install all-pack@clan         # everything
```

Browse everything with `/plugin` and open the **clan** marketplace. Update with `/plugin marketplace update clan`.

## Catalogue

| Plugin | Role | What it does | Docs |
|---|---|---|---|
| **archwyn** | Architect | Principal cloud and enterprise architect. Design, review, migration, FinOps, IaC, documents and editable PowerPoint decks for AWS, Azure, GCP, hybrid and Kubernetes. | [plugin](plugins/archwyn) · [skill](plugins/archwyn/skills/archwyn/README.md) |
| **archsmith** | Architect, DevOps | Reads your Terraform, Helm values and workflows, then builds draw.io diagrams with official AWS shapes, with overview and slide tabs. Lives in its own repo and is pinned to its releases. | [repo](https://github.com/nubeninja/archsmith) |
| **cicd-pipeline** | DevOps | Designs, writes and reviews secure CI/CD pipelines for GitHub Actions, GitLab CI and Azure Pipelines: least-privilege tokens, pinned actions, OIDC, build once and promote. | [plugin](plugins/cicd-pipeline) · [skill](plugins/cicd-pipeline/skills/cicd-pipeline/README.md) |
| **terraform-review** | DevOps | Reviews Terraform and OpenTofu code and plans before apply: destroys and replacements, state, IAM and network exposure, secrets, pinning. | [plugin](plugins/terraform-review) · [skill](plugins/terraform-review/skills/terraform-review/README.md) |
| **gitops** | DevOps | Designs, reviews and debugs Argo CD and Flux delivery: repo layout, promotion, sync policy, secrets, multi-cluster. | [plugin](plugins/gitops) · [skill](plugins/gitops/skills/gitops/README.md) |
| **container-hardening** | DevOps | Hardens Dockerfiles, images and pod specs: minimal pinned bases, non-root, no secrets in layers, scans, SBOMs, signing, restricted pod security. | [plugin](plugins/container-hardening) · [skill](plugins/container-hardening/skills/container-hardening/README.md) |
| **gaugeloom** | SRE, DevOps | Designs AWS monitoring from your IaC: budgeted SLO burn-rate and CloudWatch alerts, dashboards, Prometheus rules and Grafana, with a reason and responder action for every alert. Lives in its own repo and is pinned to its releases. | [repo](https://github.com/nubeninja/gaugeloom) |
| **threat-model** | Security | Threat models for apps, APIs, AI features, cloud and Kubernetes: data flow diagram, trust boundaries, STRIDE and LINDDUN threats, ratings and evidenced mitigations. | [plugin](plugins/threat-model) · [skill](plugins/threat-model/skills/threat-model/README.md) |
| **appsec-review** | Security | Secure code review of PRs and codebases against OWASP Top 10:2025, ASVS 5.0 and the API Security Top 10, with file and line findings, fixes and a merge verdict. | [plugin](plugins/appsec-review) · [skill](plugins/appsec-review/skills/appsec-review/README.md) |
| **compliance-gap** | Compliance | SOC 2 and ISO 27001:2022 gap analysis from repo, IaC, pipeline and policy evidence, with a control crosswalk and a prioritised remediation plan. | [plugin](plugins/compliance-gap) · [skill](plugins/compliance-gap/skills/compliance-gap/README.md) |
| **audit-evidence** | Compliance | Collects SOC 2 and ISO 27001 audit evidence with read-only commands, filed by control with timestamps, hashes, an index and a missing list. | [plugin](plugins/audit-evidence) · [skill](plugins/audit-evidence/skills/audit-evidence/README.md) |

archwyn hands draw.io diagrams to archsmith, so the two work best installed together.

## Bundles

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/how-it-fits-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/how-it-fits-light.svg">
    <img src="docs/images/how-it-fits-light.svg" alt="How the clan fits together: the marketplace offers bundles (all-pack, architect-pack, devops-pack, security-pack, compliance-pack; sre and qa packs planned). Each bundle installs skill plugins, and each plugin adds slash commands." width="880">
  </picture>
</p>

A bundle installs a group of skill plugins for one role in a single command. It has no skills of its own: it depends on the member plugins, so their commands keep their names (`/archwyn:design`, `/archsmith:diagram`).

```
/plugin install architect-pack@clan
```

| Bundle | Installs | Status |
|---|---|---|
| **architect-pack** | archwyn, archsmith | Available |
| **all-pack** | Every skill plugin in the clan | Available |
| **devops-pack** | cicd-pipeline, terraform-review, gitops, container-hardening, gaugeloom | Available |
| `sre-pack` | Incident review, runbooks, SLO design, observability checks | Planned |
| `qa-pack` | Test planning, test authoring, end-to-end and API contract tests | Planned |
| **security-pack** | threat-model, appsec-review (supply chain, secrets, cloud posture and Kubernetes security next) | Available |
| **compliance-pack** | compliance-gap, audit-evidence (PCI DSS, HIPAA, NIST CSF, policies and questionnaires next) | Available |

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
| `/archsmith:archsmith` | archsmith | `[what to draw, e.g. architecture, network, eks, cicd] [path to IaC or workflows]` | Run the archsmith skill directly |
| `/archsmith:setup` | archsmith | `[mode=skill\|agent] [dir=diagram] [slides=true\|false]` | Choose skill or agent mode, output folder and slides |
| `/archsmith:diagram` | archsmith | `[what to draw] [output path]` | Build a draw.io diagram from the repo's IaC |
| `/archsmith:refresh` | archsmith | `[path to .drawio]` | Update a diagram to match the IaC, keeping hand-made cells |
| `/archsmith:slides` | archsmith | `[path to .drawio] [topics]` | Add 1920x1080 slide tabs, one topic per tab |
| `/cicd-pipeline:cicd-pipeline` | cicd-pipeline | `[create\|review\|fix] [workflow path or goal]` | Create, review or fix a CI/CD pipeline |
| `/terraform-review:terraform-review` | terraform-review | `[path or plan.json] [focus]` | Review Terraform/OpenTofu code or a plan and give a verdict |
| `/gitops:gitops` | gitops | `[design\|review\|debug] [app, path or symptom]` | Design, review or debug Argo CD and Flux delivery |
| `/container-hardening:container-hardening` | container-hardening | `[Dockerfile, image or manifest] [focus]` | Harden a Dockerfile, image or pod spec |
| `/gaugeloom:gaugeloom` | gaugeloom | free text | Run the gaugeloom skill directly |
| `/gaugeloom:design` | gaugeloom | `[path to IaC] [-o output folder]` | Design alerts, dashboards and SLOs with the interview and a preview |
| `/gaugeloom:quick` | gaugeloom | `[path to IaC]` | Fast first look: design without the interview |
| `/gaugeloom:review` | gaugeloom | `[path to IaC]` | Audit the monitoring already in your IaC |
| `/gaugeloom:explain` | gaugeloom | `<alert, metric or resource> [output folder]` | Explain one alert, metric or threshold |
| `/gaugeloom:proposal` | gaugeloom | `[output folder] [team\|manager\|pr]` | Turn a design into a one-page proposal |
| `/gaugeloom:example` | gaugeloom | `[serverless\|terraform]` | Walk through a bundled example design |
| `/gaugeloom:learn` | gaugeloom | `<edits.json> [output folder] [--generalize]` | Apply alert changes from an edits file |
| `/gaugeloom:apply` | gaugeloom | `[output folder] [item numbers]` | Apply approved IaC patch items and show the diff |
| `/gaugeloom:check` | gaugeloom | `[output folder]` | Re-run the offline checks on a generated design |
| `/gaugeloom:help` | gaugeloom | none | List the gaugeloom commands |
| `/threat-model:threat-model` | threat-model | `[system, feature or path] [focus]` | Build or update a threat model with a threat register |
| `/appsec-review:appsec-review` | appsec-review | `[path, PR or base..head] [focus]` | Secure code review with a merge verdict |
| `/compliance-gap:compliance-gap` | compliance-gap | `[soc2\|iso27001\|both] [scope]` | SOC 2 or ISO 27001 gap analysis and remediation plan |
| `/audit-evidence:audit-evidence` | audit-evidence | `[framework and period] [controls or areas]` | Collect and index audit evidence for a period |

You can also just describe the task; skills load on their own when a request matches.

## Repo layout

```
.claude-plugin/marketplace.json   # the only marketplace file: one entry per plugin
plugins/<name>/                   # each plugin is self-contained
plugins/<role>-pack/              # bundles: plugin.json with "dependencies" only
  .claude-plugin/plugin.json      # manifest; version matches the marketplace entry
  README.md                       # plugin docs
  CHANGELOG.md                    # release notes, one section per version
  skills/<skill>/SKILL.md         # the skill Claude loads
  skills/<skill>/README.md        # human docs for that skill
  commands/ agents/ scripts/ tests/ evals/
templates/                        # skill README, SKILL.md and CHANGELOG templates
scripts/check_repo.py             # repo checks run in CI
scripts/release.py                # bump, check and release notes for one plugin
.github/workflows/                # ci.yml (plans and checks changed plugins), release.yml, security.yml
.github/tools/                    # lockfile-pinned CLI tools for CI (claude plugin validate)
```

## Releases

Each plugin is released on its own, tagged `<plugin>-vX.Y.Z`, with its notes in `plugins/<plugin>/CHANGELOG.md` and a GitHub release that carries a source archive, a SHA-256 checksum and a build provenance attestation. Once a plugin is released, the marketplace installs that tag, never an unreleased commit. To get updates:

```
/plugin marketplace update clan
/reload-plugins
```

How releases are cut: [docs/RELEASING.md](docs/RELEASING.md).

## Moving from the old repos

archwyn used to live in its own repo with its own `nubeninja` marketplace. If you installed from there:

```
/plugin marketplace remove nubeninja
/plugin marketplace add nubeninja/clan
/plugin install archwyn@clan
```

archwyn keeps its full git history under `plugins/`. archsmith and gaugeloom still live in their own repos, which also have their own marketplaces, and Clan pins their releases. Install each from one marketplace or the other, never both.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add a skill, the README and SKILL.md templates, and the checks every PR must pass. Report security issues as described in [SECURITY.md](SECURITY.md).

## License

Apache-2.0. See [LICENSE](LICENSE).
