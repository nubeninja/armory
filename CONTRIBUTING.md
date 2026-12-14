# Contributing to Clan

Clan is a Claude Code plugin marketplace. Each plugin lives in `plugins/<name>/` and holds one or more skills, plus optional commands, agents, scripts, tests and evals.

## Add a skill

1. Create the plugin folder:
   ```
   plugins/<name>/
     .claude-plugin/plugin.json   # name, version, description, author, license
     README.md                    # plugin docs
     skills/<name>/SKILL.md       # start from templates/skill/SKILL.md.template
     skills/<name>/README.md      # start from templates/skill/README.md
   ```
2. Add an entry to `.claude-plugin/marketplace.json` with `"source": "./plugins/<name>"` and the same `version` as `plugin.json`. Do not add a `marketplace.json` inside the plugin. The source stays local until the plugin's first release; `scripts/release.py bump` then pins it to the release tag.
   Copy `templates/CHANGELOG.md` to `plugins/<name>/CHANGELOG.md`.
3. Add a row to the **Catalogue** table and one row per command to the **Slash commands** table in the root `README.md`. Every skill is a command named `/<plugin>:<skill>`, and every file in `commands/` is `/<plugin>:<file name>`.
4. Add the plugin to the `dependencies` of `plugins/all-pack` and of its role bundle (`plugins/<role>-pack`), and bump each bundle's version. To start a new bundle, copy `plugins/architect-pack`: a bundle is a `plugin.json` with `dependencies` and a README, nothing else.
5. CI needs no new file: `.github/workflows/ci.yml` picks up any plugin listed in `marketplace.json` and validates it whenever its folder or marketplace entry changes. If the plugin has its own tests, add a job for them to `ci.yml` (see the `archwyn` job) and list it under `ci-ok`'s `needs`.
6. Give every skill at least one eval case in `evals/<case>/` (`case.yaml`, `prompt.md`, `graders/*.md`). The checker enforces the layout; run the suite with `claude plugin eval plugins/<name>`, or dispatch the plugin's CI workflow to run it in GitHub (signs in with workload identity federation, see `docs/RELEASING.md`).

## Add a plugin that lives in its own repo

Release it there, then add a marketplace entry with `"source": {"source": "github", "repo": "nubeninja/<name>", "ref": "vX.Y.Z"}` and `"version": "X.Y.Z"`, README catalogue and command rows, and the bundle dependencies. The daily sync keeps the pin on its latest release. See [docs/RELEASING.md](docs/RELEASING.md#external-plugins).

## Skill guidelines

- `description` says what the skill does, then "Use when ..." with the requests that should trigger it, in under 400 characters (the checker enforces both).
- Add `argument-hint` (required) so autocomplete shows how to call the skill, and `metadata.role` (architect, devops, sre, qa, security, compliance) and `metadata.lifecycle` (plan, build, run).
- Write instructions in the imperative. Keep `SKILL.md` under 500 lines and move detail into `references/`, loaded only when needed.
- Scripts use the standard library where possible. Pin any dependency and list it in the plugin README.
- Never put secrets in examples. Use placeholders such as `<API_KEY>`.
- Prefer `skills/` for new commands; `commands/` still works for existing plugins.

## Checks

Run these before opening a PR. CI runs them too.

```bash
python3 scripts/check_repo.py          # versions, pins, CHANGELOGs, skill READMEs, README tables
python3 -m unittest discover -s scripts/tests   # release script tests
claude plugin validate .               # marketplace manifest
claude plugin validate plugins/<name>  # each plugin you changed
```

Plugin tests are listed in `CLAUDE.md`. Generated eval runs (`plugins/*/evals/results/`) are ignored by git; summarise results in the plugin's `tests/RESULTS.md` instead.

## Pull requests

- Branch from `main` as `feat/<topic>`, `fix/<topic>` or `docs/<topic>`.
- Use Conventional Commits, scoped to the plugin: `feat(archwyn): add GCP cost model`.
- Add a line under `## [Unreleased]` in the changed plugin's `CHANGELOG.md` (and in the root `CHANGELOG.md` for marketplace-wide changes).
- Never edit a version or a marketplace `source` by hand. Releases are cut with `scripts/release.py bump`, one plugin at a time, as described in [docs/RELEASING.md](docs/RELEASING.md).
- Report security issues privately as described in [SECURITY.md](SECURITY.md).
