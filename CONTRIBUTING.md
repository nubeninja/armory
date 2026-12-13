# Contributing to Armory

Armory is a Claude Code plugin marketplace. Each plugin lives in `plugins/<name>/` and holds one or more skills, plus optional commands, agents, scripts, tests and evals.

## Add a skill

1. Create the plugin folder:
   ```
   plugins/<name>/
     .claude-plugin/plugin.json   # name, version, description, author, license
     README.md                    # plugin docs
     skills/<name>/SKILL.md       # start from templates/skill/SKILL.md.template
     skills/<name>/README.md      # start from templates/skill/README.md
   ```
2. Add an entry to `.claude-plugin/marketplace.json` with `"source": "./plugins/<name>"` and the same `version` as `plugin.json`. Do not add a `marketplace.json` inside the plugin.
3. Add a row to the **Catalogue** table and one row per command to the **Slash commands** table in the root `README.md`. Every skill is a command named `/<plugin>:<skill>`, and every file in `commands/` is `/<plugin>:<file name>`.
4. Add the plugin to the `dependencies` of `plugins/all-pack` and of its role bundle (`plugins/<role>-pack`), and bump each bundle's version. To start a new bundle, copy `plugins/architect-pack`: a bundle is a `plugin.json` with `dependencies` and a README, nothing else.
5. Add `.github/workflows/ci-<name>.yml`, path-filtered to `plugins/<name>/**`. A plugin with only skills and evals calls the reusable `plugin-ci.yml` (copy `ci-gitops.yml`; it calls it with the self-repository form `uses: $/.github/workflows/plugin-ci.yml`); a plugin with its own tests runs them directly (see `ci-archwyn.yml`).
6. Give every skill at least one eval case in `evals/<case>/` (`case.yaml`, `prompt.md`, `graders/*.md`). The checker enforces the layout; run the suite with `claude plugin eval plugins/<name>`, or dispatch the plugin's CI workflow to run it in GitHub (needs the `ANTHROPIC_API_KEY` secret).

## Skill guidelines

- `description` says what the skill does, then "Use when ..." with the requests that should trigger it. Aim for under 400 characters.
- Add `argument-hint` so autocomplete shows how to call the skill, and `metadata.role` (architect, devops, sre, qa, security, compliance) and `metadata.lifecycle` (plan, build, run).
- Write instructions in the imperative. Keep `SKILL.md` under 500 lines and move detail into `references/`, loaded only when needed.
- Scripts use the standard library where possible. Pin any dependency and list it in the plugin README.
- Never put secrets in examples. Use placeholders such as `<API_KEY>`.
- Prefer `skills/` for new commands; `commands/` still works for existing plugins.

## Checks

Run these before opening a PR. CI runs them too.

```bash
python3 scripts/check_repo.py          # versions, skill READMEs, README tables
claude plugin validate .               # marketplace manifest
claude plugin validate plugins/<name>  # each plugin you changed
```

Plugin tests are listed in `CLAUDE.md`. Generated eval runs (`plugins/*/evals/results/`) are ignored by git; summarise results in the plugin's `tests/RESULTS.md` instead.

## Pull requests

- Branch from `main` as `feat/<topic>`, `fix/<topic>` or `docs/<topic>`.
- Use Conventional Commits, scoped to the plugin: `feat(archwyn): add GCP cost model`.
- Bump the plugin's version in both `plugin.json` and `marketplace.json` when behaviour changes.
- Report security issues privately as described in [SECURITY.md](SECURITY.md).
