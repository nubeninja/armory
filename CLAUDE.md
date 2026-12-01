# CLAUDE.md

Armory is a Claude Code plugin marketplace (monorepo). Each plugin lives in `plugins/<name>/` and is self-contained; read that plugin's own `CLAUDE.md` or README before editing it.

## Invariants

- `.claude-plugin/marketplace.json` at the root is the only marketplace file. Plugins must not ship their own `marketplace.json`.
- Each marketplace entry has `"source": "./plugins/<name>"`, and its `version` matches `plugins/<name>/.claude-plugin/plugin.json` (archsmith also matches `package.json`; archwyn also matches `SKILL.md` metadata). Plugin tests enforce this.
- CI is per plugin: `.github/workflows/ci-<name>.yml`, path-filtered to `plugins/<name>/**`. `security.yml` covers the whole repo.
- archsmith publishes to npm from tags named `archsmith-vX.Y.Z` (see `plugins/archsmith/docs/RELEASING.md`).

## Running tests

```bash
cd plugins/archsmith && npm run check && python -m unittest discover -s test/python
cd plugins/archwyn && pip install -r requirements.txt && python -m unittest discover -s tests
```
