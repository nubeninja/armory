# CLAUDE.md

Clan is a Claude Code plugin marketplace (monorepo). Each plugin lives in `plugins/<name>/` and is self-contained; read that plugin's own `CLAUDE.md` or README before editing it.

## Invariants

- `.claude-plugin/marketplace.json` at the root is the only marketplace file. Plugins must not ship their own `marketplace.json`.
- Each marketplace entry's `source` is `"./plugins/<name>"` until the plugin's first release, then `{"source": "git-subdir", "url": "https://github.com/nubeninja/clan.git", "path": "plugins/<name>", "ref": "<name>-v<version>"}`. Its `version` matches `plugins/<name>/.claude-plugin/plugin.json` (so do each skill's `SKILL.md` `metadata.version` and README `**Version:**` line). Never edit versions or pins by hand: `python3 scripts/release.py bump <name> X.Y.Z` owns them. `check_repo.py` and plugin tests enforce this.
- External plugins live in their own repos (today `archsmith` and `gaugeloom`): their marketplace entry is `{"source": "github", "repo": "nubeninja/<name>", "ref": "v<version>"}` with no `plugins/<name>/` copy, and `scripts/sync_external.py` (daily in `sync-external.yml`) opens a PR when they release. `ci_plan.py` and `release.py` skip them.
- Every plugin has a `CHANGELOG.md` (Keep a Changelog) with an `## [Unreleased]` section; PRs add a line there. Releases are per plugin, tagged `<name>-vX.Y.Z`, and published by `release.yml` (see `docs/RELEASING.md`).
- Every `plugins/<name>/skills/<skill>/` has a `README.md` (template in `templates/skill/`), and every skill and command is listed in the root README's command table. `scripts/check_repo.py` enforces this in `ci.yml`, along with skill descriptions (under 400 characters, saying "Use when") and an `argument-hint` on every skill.
- Bundles are `plugins/<role>-pack/` with only `plugin.json` (`dependencies` on skill plugins), a README and a CHANGELOG. `all-pack` must depend on every skill plugin. Skills carry `metadata.role` and `metadata.lifecycle`; the checker enforces both.
- CI is one workflow, `.github/workflows/ci.yml`: `scripts/ci_plan.py` lists the plugins a change touches (its folder or its marketplace entry; shared scripts and CI plan all of them), each runs the reusable `plugin-ci.yml` (validate, eval layout check, evals on manual dispatch), and archwyn also runs its own tests. The `ci ok` job is the required check. A new plugin needs no workflow of its own. `security.yml` covers the whole repo, with `security ok` as its required check. Shared setup lives in `.github/actions/` (`setup-claude-cli`, `anthropic-federation`); evals sign in with workload identity federation, never an API key.

## Running tests

```bash
python3 scripts/check_repo.py && python3 -m unittest discover -s scripts/tests && claude plugin validate .
cd plugins/archwyn && pip install -r requirements.txt && python -m unittest discover -s tests
```
