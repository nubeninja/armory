# Changelog

Marketplace-wide changes to Clan are recorded here: new plugins and bundles, renames, CI and the
release process. Each plugin keeps its own changelog in `plugins/<name>/CHANGELOG.md`, and each
plugin release is tagged `<name>-vX.Y.Z` with those notes as its GitHub release. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); see [docs/RELEASING.md](docs/RELEASING.md).

## [Unreleased]

### Added

- Evals sign in to Claude with workload identity federation instead of a stored
  `ANTHROPIC_API_KEY` (composite action `.github/actions/anthropic-federation`; the Console rule
  accepts only this repository's `main`, `release/*` and tags). Shared setup moved to
  `.github/actions/setup-claude-cli`. `security.yml` has a `security ok` aggregate job, every
  job runs harden-runner, gitleaks is 8.30.1, and `docs/RELEASING.md` lists the rulesets and
  Actions settings.
- Release process modeled on gaugeloom: one release per plugin, tagged `<plugin>-vX.Y.Z`
  (pre-releases `-alpha.N`, `-beta.N`, `-rc.N`), a `CHANGELOG.md` in every plugin,
  `scripts/release.py` (`status`, `bump`, `check`, `notes`), and a `release` workflow that
  verifies the tag, runs the plugin's checks, and publishes a GitHub release with a source
  archive, a SHA-256 checksum and a signed build provenance attestation.
- Released plugins are pinned in `marketplace.json` to their release tag with a `git-subdir`
  source, so users install tagged releases, never an unreleased commit on `main`. A plugin keeps
  its `./plugins/<name>` source until its first release.
- `scripts/check_repo.py` checks every plugin has a CHANGELOG with an `[Unreleased]` section and
  that each pin matches the plugin's version.
- Pull request template with the release checklist.
- One `ci.yml` replaces `validate.yml` and the ten `ci-<plugin>.yml` files. `scripts/ci_plan.py`
  works out which plugins a change touches (a plugin's folder or its own marketplace entry), each
  is checked through `plugin-ci.yml`, and a `ci ok` job always reports so it can be the required
  check on `main`. New plugins need no workflow of their own.
- actionlint in `security.yml`, alongside zizmor.
- Eval suites: at least 3 cases per skill plugin (the checker enforces it), new mode cases for
  archsmith, cicd-pipeline, container-hardening, gitops and terraform-review, and routing graders
  (`tool_used: Skill`) that check each skill fires for its own requests and stays quiet for
  another skill's (`routing-not-for-me` case in every skill plugin).
- Release eval gate: a release runs the plugin's eval suite (one run per case, at most $5) and
  needs a 0.8 score; the result goes in the release notes.
- External plugins: `gaugeloom` is listed from its own repo, pinned to its release tag
  (`v0.1.0-beta.2`), and is part of `devops-pack` and `all-pack`. `scripts/sync_external.py` and
  the daily `sync-external.yml` workflow open a pull request when it releases.
- `.pre-commit-config.yaml` with file hygiene, gitleaks, zizmor, actionlint, the repo checks and the
  plugin tests (on push); OpenSSF Scorecard workflow; harden-runner on the release and sync jobs;
  issue templates for skill bugs and skill requests.
- archwyn CI and release install `requirements-ci.txt`, locked with hashes.
- The repo checker requires every skill description to say "Use when" in under 400 characters,
  and every skill to have an `argument-hint` (added to archsmith; gitops' description trimmed).

### Changed

- archsmith moved out of clan: it is now an external plugin pinned to its own release tag (`v0.2.2`,
  `nubeninja/archsmith`), released from that repo (GitHub release, source archive, attestation and
  npm). `plugins/archsmith/` and `release-archsmith.yml` are removed, and `architect-pack` and
  `all-pack` still depend on it. The daily sync opens a pull request for each new archsmith release.

- CI caches the pinned Claude Code CLI install (release workflows still never use a cache).
- `develop` branch triggers removed; work merges into `main` through pull requests.
- SECURITY.md: fixes go to the latest release of each plugin.

- `release-archsmith.yml` also checks the archsmith CHANGELOG and publishes the same notes,
  source archive, checksum and provenance as the other plugins, alongside the npm package.

## 2026-12-13

### Changed

- The marketplace was renamed from `armory` to `clan` (repository `nubeninja/clan`); plugins
  install as `<plugin>@clan`.
