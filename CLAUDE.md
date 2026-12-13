# CLAUDE.md

Armory is a Claude Code plugin marketplace (monorepo). Each plugin lives in `plugins/<name>/` and is self-contained; read that plugin's own `CLAUDE.md` or README before editing it.

## Invariants

- `.claude-plugin/marketplace.json` at the root is the only marketplace file. Plugins must not ship their own `marketplace.json`.
- Each marketplace entry has `"source": "./plugins/<name>"`, and its `version` matches `plugins/<name>/.claude-plugin/plugin.json` (archsmith also matches `package.json`; archwyn also matches `SKILL.md` metadata). Plugin tests enforce this.
- Every `plugins/<name>/skills/<skill>/` has a `README.md` (template in `templates/skill/`), and every skill and command is listed in the root README's command table. `scripts/check_repo.py` enforces this in `validate.yml`.
- Bundles are `plugins/<role>-pack/` with only `plugin.json` (`dependencies` on skill plugins) and a README. `all-pack` must depend on every skill plugin. Skills carry `metadata.role` and `metadata.lifecycle`; the checker enforces both.
- CI is per plugin: `.github/workflows/ci-<name>.yml`, path-filtered to `plugins/<name>/**`. Skill-only plugins call the reusable `plugin-ci.yml` (validate, eval layout check, and evals on manual dispatch). `security.yml` covers the whole repo.
- archsmith publishes to npm from tags named `archsmith-vX.Y.Z` (see `plugins/archsmith/docs/RELEASING.md`).

## Running tests

```bash
python3 scripts/check_repo.py && claude plugin validate .
cd plugins/archsmith && npm run check && python -m unittest discover -s test/python
cd plugins/archwyn && pip install -r requirements.txt && python -m unittest discover -s tests
```
