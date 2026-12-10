<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/logo.svg">
    <img src="assets/logo.svg" alt="Archwyn: your principal cloud and enterprise architect" width="460">
  </picture>
</p>

<p align="center">
  <b>Your principal cloud &amp; enterprise architect.</b><br>
  A Claude Code plugin and Agent Skill for AWS, Azure, Google Cloud, hybrid, multi-cloud, on-prem and Kubernetes consulting.
</p>

<p align="center">
  <img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-3730A3">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-0D9488">
  <img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-1E1B4B">
</p>

<p align="center">
  <a href="#installation">Install</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#usage-examples">Usage</a> ·
  <a href="#archwyn-vs-plain-claude">vs plain Claude</a> ·
  <a href="#sample-outputs">Samples</a>
</p>

---

Archwyn (pronounced *AHRK-win*) turns Claude into a senior architecture consultant. It does not just answer questions. It runs the engagement: discovery, current-state assessment, target architecture, validation, implementation planning, IaC and pipelines, documentation and executive PowerPoint decks. Along the way it challenges assumptions, shows trade-offs, labels what is verified versus assumed, and never invents prices.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/engagement-workflow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/diagrams/engagement-workflow.svg">
  <img src="assets/diagrams/engagement-workflow.svg" alt="Engagement workflow">
</picture>

----

## Why Archwyn

Plain Claude answers technical questions well. Archwyn runs the engagement around the question.

1. **A consulting workflow, not just answers.** It asks the discovery questions that change the design, challenges the brief ("do you need Kubernetes, multi-cloud, active-active?"), shows trade-offs and rejected options, gives a prioritized roadmap and can turn it into an executive deck.
2. **Deliverables people can use in a client meeting.** Native, editable PowerPoint (real shapes and connectors, speaker notes, not pictures), HLD/LLD/ADR documents from templates, and draw.io diagrams drawn through the archsmith skill.
3. **Honesty rules.** It never quotes a price, limit or API feature from memory. Cost is a model with blank, sourced unit prices; every fact is labelled Verified, Estimated or Assumed; every decision has a revisit trigger.
4. **Easy install.** Two plugin commands to install, one command (`/archwyn:setup`) to check and configure. See [Installation](#installation).
5. **Compared with plain Claude on the same prompts.** See the [side-by-side results](#archwyn-vs-plain-claude).

## Contents
- [Why Archwyn](#why-archwyn)
- [What it does](#what-it-does)
- [Repository layout](#repository-layout)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Usage examples](#usage-examples)
- [Archwyn vs plain Claude](#archwyn-vs-plain-claude)
- [Bundled tools](#bundled-tools)
- [Testing](#testing)
- [Limitations](#limitations)
- [Roadmap](#roadmap)

## What it does

| Area | Capabilities |
|---|---|
| Consulting lifecycle | Discovery questionnaires, requirements, RAID registers, maturity assessments, gap analysis, target state, validation, roadmaps, handover |
| Enterprise architecture | Capability maps, portfolio (TIME, 7 Rs), principles, governance, TOGAF/ArchiMate vocabulary, ADRs, lifecycle management |
| Cloud platforms | AWS, Azure and GCP landing zones, identity, networking, compute, data, security, operations; hybrid/VMware/OpenShift/edge |
| Multi-cloud decisions | Weighted scorecards, service equivalence map, portability strategy. Recommends multi-cloud only with a real driver |
| Networking | IP planning, hub-spoke/transit, DNS, load balancing, firewalls, Direct Connect / ExpressRoute / Interconnect |
| Security | Zero Trust, IAM, keys and secrets, posture, threat modelling (STRIDE), compliance mapping (CIS, NIST, ISO 27001, SOC 2, PCI DSS, GDPR, OWASP) |
| DevSecOps and platform | CI/CD, GitOps, Terraform/OpenTofu/Terragrunt/CDK/Bicep/Ansible, policy as code, supply chain, IDPs, golden paths |
| Kubernetes | EKS/AKS/GKE/OpenShift design, tenancy, hardening, autoscaling, multi-cluster |
| SRE and FinOps | SLOs, observability, incidents, chaos and DR testing; cost models, TCO, ROI, commitments, unit economics |
| Data and AI | Lakehouse, streaming, governance, MLOps, GenAI, RAG, vector databases, GPU serving, LLMOps |
| Deliverables | 22-section architecture documents, HLD/LLD, ADRs, Mermaid/PlantUML/Structurizr/draw.io diagrams, **editable PPTX decks** |

## Repository layout

```
archwyn/
├── .claude-plugin/
│   └── plugin.json                 # plugin manifest (Claude Code)
├── assets/                         # logo and draw.io diagrams (.drawio source + .svg)
├── commands/                       # /archwyn:setup  /archwyn:design  /archwyn:review  /archwyn:deck  /archwyn:diagram
├── skills/archwyn/
│   ├── SKILL.md                    # Lead consultant: behaviour, workflow, routing, standards
│   ├── references/                 # 20 specialist modules, loaded only when needed
│   │   ├── consulting-methodology.md   enterprise-architecture.md   solution-architecture.md
│   │   ├── aws-architecture.md         azure-architecture.md        gcp-architecture.md
│   │   ├── hybrid-cloud.md             multi-cloud-decision.md      networking.md
│   │   ├── cloud-security.md           devsecops.md                 platform-engineering.md
│   │   ├── kubernetes.md               sre-observability.md         finops.md
│   │   ├── data-ai-architecture.md     architecture-diagrams.md     powerpoint-design.md
│   │   └── migration-modernization.md  documentation-standards.md
│   ├── templates/                  # 9 fill-in deliverable skeletons
│   │   ├── architecture-document.md (22 sections)   hld-template.md   lld-template.md
│   │   ├── adr-template.md   assessment-template.md   migration-plan.md
│   │   └── risk-register.md (RAID)   implementation-roadmap.md   executive-presentation.md
│   └── scripts/
│       ├── generate_pptx.py                      # JSON/YAML spec -> editable consulting PPTX (12 slide types)
│       ├── generate_architecture_diagrams.py     # one model -> Mermaid, PlantUML, Structurizr DSL, draw.io (fallback)
│       ├── validate_diagrams.py                  # static checks for diagram sources and Markdown blocks
│       └── validate_artifacts.py                 # Terraform, Kubernetes, Dockerfile, CI, Bicep, shell, secrets
├── examples/                       # sample outputs for six typical briefs, plus a comparison with plain Claude
│   ├── aws-landing-zone/   azure-landing-zone/   gcp-landing-zone/
│   └── hybrid-cloud/   kubernetes-platform/   enterprise-devsecops/
├── evals/                          # 10 acceptance scenarios (claude plugin eval layout)
├── tests/                          # unit tests, rubrics, insecure fixtures
├── requirements.txt
├── LICENSE                         # Apache-2.0
└── README.md
```

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/how-it-works-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/diagrams/how-it-works.svg">
  <img src="assets/diagrams/how-it-works.svg" alt="How Archwyn works">
</picture>

- **Progressive disclosure.** Only the name and description are always loaded. `SKILL.md` (about 170 lines) loads when the skill triggers. Specialist files load only for the domains a request touches, so a Kubernetes question doesn't pull in FinOps.
- **Lead consultant + specialists.** `SKILL.md` detects every domain involved, reads the matching references, and merges them into one recommendation, resolving conflicts between specialists explicitly.
- **Consulting behaviour.** It asks decision-changing questions before designing, challenges unjustified complexity (multi-cloud, Kubernetes, active-active), uses a fixed decision format (recommendation, alternatives, cost/ops/security implications, revisit trigger), and labels facts as Verified / Estimated / Assumed.
- **Token-lean by design.** Quick, Standard and Full depth modes (Standard by default), long output goes to files with a short chat summary, one to two references loaded per request, and decisions kept in a short `project-context.md` so follow-up turns do not re-derive them.
- **Honesty guardrails.** It never states prices, limits or API features from memory. It verifies against official sources when web access exists, otherwise it gives formulas and placeholders. Code is labelled `EXAMPLE`, `PROTOTYPE` or `PRODUCTION-READY`.

## Installation

**Claude Code plugin marketplace (recommended).** Same flow as archsmith:
```
/plugin marketplace add nubeninja/armory
/plugin install archwyn@armory
```
Then install the companion skill that draws the draw.io diagrams (same marketplace):
```
/plugin install archsmith@armory
```
Then run `/archwyn:setup` once: it checks Python, the script packages, archsmith and the optional tools, and offers to install what is missing. The commands `/archwyn:design`, `/archwyn:review`, `/archwyn:deck` and `/archwyn:diagram` become available, and the skill also triggers on its own when you describe cloud architecture work. For the scripts, install the Python dependencies once: `pip install -r requirements.txt` (use the plugin's folder, or copy `requirements.txt` next to your project).

**Claude Code (manual, personal):**
```bash
cp -R skills/archwyn ~/.claude/skills/archwyn
pip install -r requirements.txt
```
**Claude Code (manual, project):** copy `skills/archwyn` to `.claude/skills/archwyn/` in the repository.

**Claude.ai / Claude desktop:** add the `skills/archwyn` folder (it contains `SKILL.md` at its root) under *Settings → Capabilities → Skills*. Code execution must be enabled for the scripts.

**Claude API / Agent SDK:** upload the `skills/archwyn` folder through the Skills API and attach it to the container. See the Anthropic docs on Agent Skills for the current endpoints.

Dependencies (only for the scripts): Python 3.9+, `python-pptx`, `PyYAML`; optional `defusedxml`. Optional external tools that the skill recommends for deeper validation: `terraform`/`tofu`, `tflint`, `checkov` or `trivy`, `kubeconform`, `actionlint`, `zizmor`, Mermaid CLI (`mmdc`), LibreOffice (to render decks for visual checks), the draw.io CLI (used by archsmith for render checks).

## Usage examples

Just ask; the skill triggers on cloud architecture work:

- "Design an enterprise AWS landing zone for a regulated insurer using Control Tower and Terraform."
- "We're told to go multi-cloud. AWS or GCP or both? Here's our context…"
- "Review this architecture and give me a prioritized remediation roadmap." (paste a description, diagram, or IaC)
- "Create a 12-slide board deck proposing our Azure migration. Save it as proposal.pptx."
- "Compare the monthly cost of this workload on AWS, Azure and GCP."
- "Write the GitLab pipeline with SAST, SCA, IaC scanning, SBOM and Cosign signing."

Use the scripts directly:
```bash
# Editable deck
python skills/archwyn/scripts/generate_pptx.py --example > deck.json      # sample spec
python skills/archwyn/scripts/generate_pptx.py deck.json -o proposal.pptx --theme consulting

# Text diagrams in four formats from one model (draw.io via archsmith is preferred for .drawio)
python skills/archwyn/scripts/generate_architecture_diagrams.py --example > model.yaml
python skills/archwyn/scripts/generate_architecture_diagrams.py model.yaml --out diagrams/
python skills/archwyn/scripts/validate_diagrams.py diagrams/

# Static checks for generated code
python skills/archwyn/scripts/validate_artifacts.py path/to/iac-or-manifests --min-severity WARN
```

## Sample outputs

See [`examples/`](examples/README.md) for six sample engagements (AWS, Azure and Google Cloud foundations, hybrid connectivity, a multi-team EKS platform, a secure CI/CD platform). They show what you get when you use Archwyn; they are fictional and not part of the installed skill.

## Archwyn vs plain Claude

Four of the acceptance prompts were run through plain Claude (same model, no skill) and compared with Archwyn. Full write-up with excerpts and deck screenshots: [`examples/comparison/`](examples/comparison/README.md).

| | Plain Claude | Archwyn |
|---|---|---|
| Assertions passed (4 prompts, 23 checks) | 20 | 23 |
| Dollar figures quoted in the three written answers | 11, from memory | 0 |
| Facts labelled Verified / Estimated / Assumed | 1 | 68 |
| Decision revisit triggers | 0 | 12 |
| Board deck: native connectors / speaker notes | 0 / none | 19 / 11 slides |
| Length of the three written answers | about 6,600 words | about 17,100 words |

On technical content plain Claude held up well (the architecture review found the same problems). The differences are in framing and honesty: assumptions, alternatives, and not inventing numbers. Archwyn writes two to four times more; ask for a one-page summary when you only want the headline. One run per prompt, so treat this as indicative.

## Bundled tools

| Script | What it does | Notes |
|---|---|---|
| `generate_pptx.py` | Builds 16:9 consulting decks from a spec: title, section, bullets, two_column, table, architecture (native boxes, groups and glued connectors), roadmap, decision, risks (RAG-coloured), metrics, quote, closing. Speaker notes, footers, sources, 5 themes. Flags shapes outside slide bounds. | Every element is a native, editable PowerPoint object |
| `generate_architecture_diagrams.py` | One YAML/JSON model (groups, nodes, edges) produces Mermaid, PlantUML, Structurizr DSL and a simple draw.io fallback (use archsmith for real draw.io work) | Refuses dangling references; warns on unlabeled edges and missing boundaries |
| `validate_diagrams.py` | Lints `.mmd`, `.puml`, `.dsl`, `.drawio`, models, and Mermaid/PlantUML blocks inside Markdown | Uses `mmdc` to test-render if installed |
| `validate_artifacts.py` | Terraform (pinning, backend, open admin ports, wildcard IAM, encryption, public DBs/buckets, variables), Kubernetes (image pinning, resources, probes, securityContext, privileged, secrets in env, PDB/NetworkPolicy hints), Dockerfiles, GitHub Actions (SHA pinning, permissions, `pull_request_target`, static creds, injection), GitLab CI, Bicep, shell, secret scan, maturity labels | A fast first gate, not a replacement for terraform validate/tflint/checkov/kubeconform/actionlint |

## Testing

```bash
python -m unittest discover -s tests -v        # 25 structural, functional and packaging tests
claude plugin eval . --allow-tools Write,Edit,Bash   # 10 behavioural scenarios (real model runs)
```
See [`tests/skill-evaluation.md`](tests/skill-evaluation.md) for the scenarios and routing checks, and the rubrics in `tests/` for manual grading. The latest results are in [`tests/RESULTS.md`](tests/RESULTS.md).

## Limitations

- **Point-in-time knowledge.** Cloud services, names, limits and prices change constantly. The references flag version-sensitive facts and the skill is told to verify them. Without web access it can only give methods and placeholders for prices.
- **No live environment access.** It reviews what you give it (descriptions, diagrams, IaC, exports). It does not scan your cloud accounts unless you connect tools that can.
- **Static validators.** The bundled validators are heuristic. Run the real toolchain (terraform validate, tflint, checkov/trivy, kubeconform, actionlint) in CI.
- **Samples are samples.** `examples/` shows what Archwyn produces for fictional briefs. Sample IaC is labelled `EXAMPLE` and needs your naming, networking, versions and review before use. GitHub Action SHAs in the examples are left as placeholders on purpose.
- **Diagrams.** draw.io files are produced by the archsmith skill (official AWS shapes; other clouds appear as labelled boxes). The bundled generator's draw.io output is only a simple grid-layout fallback. Mermaid, PlantUML and Structurizr come from the bundled generator.
- **Decks.** The PPTX generator produces clean, editable consulting layouts, not brand templates. Pass `theme_overrides` for colours and fonts, or restyle in PowerPoint.
- **Not professional certification.** Compliance outputs say "designed to support" controls; auditors certify.

## Roadmap

- Pricing helpers that query the AWS Price List API, Azure Retail Prices API and GCP Cloud Billing Catalog when network access is available.
- Optional connectors for read-only posture data (Security Hub, Defender for Cloud, SCC) to ground reviews in real findings.
- Brand template support in `generate_pptx.py` (start from a client .potx) and native charts.
- More sample outputs: data platform, GenAI/RAG platform, SAP on cloud, sovereign cloud.
- Trigger-description optimization runs and a larger eval set with baselines.

## License

Apache License 2.0. See [LICENSE](LICENSE).
