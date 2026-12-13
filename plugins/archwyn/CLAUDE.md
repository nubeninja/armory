# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

Archwyn is a Claude Code **plugin** (and Agent Skill) that makes Claude act as a cloud/enterprise architecture consultant. There is no application to build: the "product" is prompt content (Markdown) plus four stdlib-ish Python helper scripts. Most changes are edits to Markdown guidance, so consistency between files matters more than code structure.

## Commands

```bash
pip install -r requirements.txt                 # python-pptx, PyYAML, optional defusedxml (scripts only)
python -m unittest discover -s tests -v         # all 25 tests, no model calls
python -m unittest tests.test_skill.TestPptx -v # one test class
python -m unittest tests.test_skill.TestSkillStructure.test_frontmatter   # one test
claude plugin eval . --allow-tools Write,Edit,Bash   # behavioural evals in evals/ (real model runs)

# Scripts (run from repo root)
python skills/archwyn/scripts/generate_pptx.py --example > deck.json
python skills/archwyn/scripts/generate_pptx.py deck.json -o out.pptx --theme consulting
python skills/archwyn/scripts/generate_architecture_diagrams.py model.yaml --out diagrams/
python skills/archwyn/scripts/validate_diagrams.py <path> [--strict] [--no-render]
python skills/archwyn/scripts/validate_artifacts.py <path> [--format json] [--min-severity WARN]
```

## Architecture

- `.claude-plugin/plugin.json`: packaging. This plugin lives in the `clan` monorepo at `plugins/archwyn`; the marketplace is the root `.claude-plugin/marketplace.json` (entry `source: "./plugins/archwyn"` until the first tagged release, then a `git-subdir` source pinned to the `archwyn-vX.Y.Z` tag). **Version must match in `plugin.json`, the archwyn entry of the root `marketplace.json` and `SKILL.md` `metadata.version`** (a test enforces this).
- `commands/*.md`: slash commands (`/archwyn:design|review|deck|diagram|setup`). Each needs frontmatter starting with `description:`.
- `skills/archwyn/SKILL.md`: the single entry point (must stay the only `SKILL.md` outside `evals/`, under 500 lines). It holds behaviour rules, workflow, a **routing table** mapping request signals to `references/*.md`, output standards, and a reference index.
- `skills/archwyn/references/`: specialist modules loaded on demand (progressive disclosure). `templates/`: fill-in deliverable skeletons. `scripts/`: generators/validators referenced from SKILL.md.
- `examples/`: fictional sample engagements (incl. Terraform, diagrams, a GitLab CI file, and `comparison/` for Archwyn vs plain Claude). They are not part of the installed skill, but tests scan them, so they must pass the validators.
- `evals/<name>/`: `prompt.md` (frontmatter), `case.yaml` (`schema_version: "1.1"`, `name` equals folder name), and `graders/*.md` (must start with `---\ntype: llm`). Need at least 10 cases.
- `tests/`: `test_skill.py` plus manual rubrics; `tests/fixtures/bad/` holds deliberately insecure files the validators must flag. Never copy those elsewhere.

## Invariants the tests enforce (keep in sync when editing)

- Every `references/`, `templates/` or `scripts/` path named in backticks in SKILL.md must exist, and every reference file must be routed in the routing table; every template must be listed.
- Long reference files need a contents section.
- No hard-coded prices in `references/*.md` or `examples/**/*.md`. The skill's core rule is to never state prices, limits or API features from memory; use formulas and placeholders.
- Diagram sources in `references/`, `examples/` and `templates/` (Mermaid/PlantUML blocks, `.drawio`) must validate; `examples/` must have zero validator errors. GitHub Action SHAs in examples are intentionally `<SHA>` placeholders.
- draw.io diagrams are delegated to the companion `archsmith` plugin; do not hand-write draw.io XML. Mermaid/PlantUML/Structurizr stay in this repo. `generate_architecture_diagrams.py` only emits a simple draw.io fallback.
- Code in guidance and examples is labelled `EXAMPLE`, `PROTOTYPE` or `PRODUCTION-READY`.
- `SKILL.md` frontmatter keys are limited to `name, description, license, allowed-tools, metadata, compatibility`; description ≤ 1024 chars with no `<` or `>`.

## Token economy (read and search economically)

- Start from this file and `skills/archwyn/SKILL.md`. Do not list or glob `examples/`, `evals/` or `references/` recursively.
- Find, then read a slice: `Grep` for the term, then `Read` with `offset`/`limit`. Each reference starts with a Contents list; use it to jump to a section.
- Scripts: grep for `def ` or `class ` first; do not read a whole script to change one function.
- Never read: `examples/**` (generated samples), `evals/**/graders`, `tests/fixtures/bad/**`, `*.drawio`, `*.puml`, `*.dsl`, `*.mmd` (generated from the sibling `*.yaml`), images, `__pycache__`.
- Do not paste whole files into replies or subagent prompts; give paths and line ranges.

## Standing rules

- Address Parth by name in replies.
- GitHub is read-only. Never commit, stage, push, branch or open PRs; Parth does all git himself.
- Never delete or destroy anything without Parth's confirmation. Never hand over zip files; edit files in place.
- Never state a price, quota, limit, API feature or version from memory in skill content. Label facts Verified, Estimated or Assumed.
- Release: `python3 scripts/release.py bump archwyn X.Y.Z` from the clan root sets the version in `plugin.json`, the archwyn entry of the root `marketplace.json`, `SKILL.md` metadata and the skill README together, and pins the marketplace to the `archwyn-vX.Y.Z` tag. Add notes under `## [Unreleased]` in `CHANGELOG.md`. See `docs/RELEASING.md` at the clan root.
- Finish by running the tests; update `tests/RESULTS.md` only after a real new run.

## Notes

- `tests/RESULTS.md` records the latest eval/test run; update it if you re-run evals. It states plainly that keyword grading shows coverage, not correctness.
- `__pycache__` files exist under `skills/` and `tests/`; they are untracked noise.
