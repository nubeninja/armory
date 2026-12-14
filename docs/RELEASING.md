# Releasing Clan plugins

Clan ships 15 plugins (skill plugins and `-pack` bundles) from one repository. Each plugin is
released on its own: a release is a git tag `<plugin>-vX.Y.Z`, and GitHub Actions does the rest.
This page covers how versions are numbered, how users get a release, and the steps to cut one.
The process is modeled on [gaugeloom](https://github.com/nubeninja/gaugeloom/blob/main/docs/RELEASING.md),
adapted for many plugins in one repo.

## How users get a release

Users add the `clan` marketplace and install plugins from it. Claude Code reads
`.claude-plugin/marketplace.json` from `main`, and for every released plugin that file pins the
plugin's folder to its release tag:

```json
"source": {
  "source": "git-subdir",
  "url": "https://github.com/nubeninja/clan.git",
  "path": "plugins/gitops",
  "ref": "gitops-v0.2.0"
}
```

So an install or update fetches that plugin's folder at the tagged commit, never whatever is on
`main` right now. Unlike gaugeloom, `main` does not have to equal the latest release: work merges
into `main` as usual, and each plugin's pin moves only when that plugin is released.

A plugin that has never been released keeps `"source": "./plugins/<name>"`, which installs from
`main`. Its first `bump` switches it to a pinned source.

Claude Code compares the `version` in `plugins/<name>/.claude-plugin/plugin.json` to decide
whether an installed plugin is out of date, so **every release changes that version**.
`scripts/release.py bump` keeps all the copies in step: `plugin.json`, the marketplace entry's
`version` and pin, every skill's `SKILL.md` `metadata.version` and README `**Version:**` line.
`scripts/check_repo.py`, the plugin tests and the release workflows refuse a mismatch.

Third-party marketplaces do not auto-update by default, so release notes always repeat the update
commands (`/plugin marketplace update clan`, then `/reload-plugins`).

## Version numbers

[Semantic Versioning](https://semver.org/), tag `<plugin>-vMAJOR.MINOR.PATCH`, pre-releases as
`-alpha.N`, `-beta.N` or `-rc.N` (for example `archwyn-v1.1.0-beta.1`). While a plugin's major is
0:

| Change | Bump | Example |
|---|---|---|
| Fix, wording, reference correction, eval change, doc change | PATCH | 0.2.0 to 0.2.1 |
| New skill, command, reference area, framework or output | MINOR | 0.2.1 to 0.3.0 |
| Renamed or removed command, or a changed argument shape | MINOR, called out under **Breaking** | 0.3.0 to 0.4.0 |
| Stable promise for commands and outputs | 1.0.0 | |

From 1.0.0 on (archwyn is there already), breaking changes bump MAJOR.

Bundles (`*-pack`) follow the same rules for what they install: MINOR when a dependency is added,
and **Breaking** when one is removed. A release of a skill plugin does not need a bundle release,
because bundles depend on plugins by name and the marketplace pins each plugin.

Public interface: slash command names and arguments, and the files a skill writes. Tags with a
hyphen publish as GitHub pre-releases.

## Changelogs

- `plugins/<name>/CHANGELOG.md` for each plugin, in [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
  format with an `## [Unreleased]` section on top. Every pull request that changes a plugin adds a
  line there (Added, Changed, Fixed, Removed, Security, or **Breaking**).
- `CHANGELOG.md` at the root, for marketplace-wide changes only: new plugins and bundles, renames,
  CI and this process.
- `bump` moves the Unreleased notes under the new version. The release notes are that section.

## Steps to cut a release

```bash
git switch main && git pull
git switch -c release/gitops-v0.2.0
python3 scripts/release.py status                 # what changed since each plugin's last tag
python3 scripts/release.py bump gitops 0.2.0      # versions, marketplace pin, CHANGELOG section
$EDITOR plugins/gitops/CHANGELOG.md               # tidy the new section
python3 scripts/check_repo.py && python3 scripts/release.py check gitops-v0.2.0
git commit -am "release(gitops): v0.2.0"
git push -u origin release/gitops-v0.2.0          # open a pull request into main, wait for CI
# merge the pull request, then tag main straight away:
git switch main && git pull
git tag -s gitops-v0.2.0 -m "gitops v0.2.0"       # -s signs the tag; use -a if you have no signing key
git push origin gitops-v0.2.0
```

Several plugins can go out in one release pull request: run `bump` for each, then push one tag per
plugin after the merge.

**Tag right after the merge.** Between the merge and the tag, `main`'s marketplace file names a tag
that does not exist yet, so a fresh install of that plugin fails in that window.

The `Release` workflow (`.github/workflows/release.yml`) then:

1. reads the plugin and version from the tag and checks them against `plugin.json`, the
   marketplace version and pin, and the plugin's CHANGELOG, and checks the tagged commit is on `main`
2. runs the repo checks, the release script tests, `claude plugin validate` on the marketplace and
   the plugin, the eval layout check, and the plugin's own tests if it has any
3. builds `<plugin>-vX.Y.Z.tar.gz` from `plugins/<plugin>` with a SHA-256 file and a signed build
   provenance attestation (`gh attestation verify gitops-v0.2.0.tar.gz --repo nubeninja/clan`)
4. publishes the GitHub release: the CHANGELOG section, the commits that touched the plugin since
   its previous tag, the install and update commands, and a compare link

The publish job runs in the `release` environment, so a required reviewer gets a final approval
click before anything is published.

## When something goes wrong

- **The workflow fails before publishing:** fix on a branch and merge it into `main`, delete the
  tag locally and on GitHub (only the tag; nothing was published), and tag the new commit.
- **A bad release is out:** never move or reuse a tag that has a release (the marketplace points
  users at it). Release a fixed patch version instead.
- **A fix must reach users now:** it is a normal patch release of that plugin: fix, `bump X.Y.Z+1`,
  merge, tag.

## First release of every plugin

Each plugin starts on a local `./plugins/<name>` source. To move them all to pinned releases at
their current versions:

```bash
for p in $(python3 -c "import json;print(' '.join(x['name'] for x in json.load(open('.claude-plugin/marketplace.json'))['plugins'] if isinstance(x['source'],str)))"); do
  python3 scripts/release.py bump "$p" "$(python3 -c "import json;print(json.load(open('plugins/$p/.claude-plugin/plugin.json'))['version'])")"
done
```

Merge that as one release pull request, then push one tag per plugin from `main`. External
plugins (`archsmith`, `gaugeloom`) are skipped: they release from their own repos.

## External plugins

Some plugins live in their own repos and release there: today `archsmith`
(`nubeninja/archsmith`, which also publishes to npm) and `gaugeloom` (`nubeninja/gaugeloom`).
Clan holds no copy. Its marketplace entry pins the plugin repo's
release tag, and its `version` matches that tag:

```json
{
  "name": "gaugeloom",
  "source": { "source": "github", "repo": "nubeninja/gaugeloom", "ref": "v0.1.0-beta.2" },
  "version": "0.1.0-beta.2"
}
```

- **Release** in the plugin's own repo, with its own process (gaugeloom's is in its
  `docs/RELEASING.md`). Nothing is tagged in clan.
- **Sync:** `.github/workflows/sync-external.yml` runs `scripts/sync_external.py` every day. When a
  newer `vX.Y.Z` tag exists (pre-releases only while the pin is a pre-release) and that tag's
  `plugin.json` has the same version, it opens one pull request that moves the pin and notes it in
  the root CHANGELOG. Merge it after CI passes. Run it by hand with
  `python3 scripts/sync_external.py` (or `--check` to only report).
- **Faster sync (optional):** the plugin repo's release workflow can send a `repository_dispatch` of
  type `external-release` to `nubeninja/clan`, which runs the sync straight away. That needs a
  token with access to clan in the plugin repo.
- **CI on sync pull requests:** pull requests opened with the default `GITHUB_TOKEN` do not start
  CI, so add a `CLAN_SYNC_TOKEN` secret (fine-grained token or GitHub App token with contents and
  pull-requests write on clan).
- **Add one:** add the marketplace entry as above, a README catalogue row and command rows, and add
  it to `all-pack` and its role bundle. `check_repo.py` checks the pin matches the version and that
  no `plugins/<name>/` copy exists. Bundles can depend on external plugins like any other.
- Never list the same plugin from two marketplaces in one install; users should install it from
  clan or from its own marketplace, not both.

## Repository settings (GitHub UI)

The workflows are only half of the protection; these settings make them hold against outsiders.

**Rulesets** (Settings > Rules). Nobody but a repository admin can push, tag or delete:

- **Main**: pull requests required, force pushes and deletion blocked, signed commits, and the
  required checks **`ci ok`** and **`security ok`** (one aggregate job per workflow, so a plugin
  that was not planned never leaves a check "expected").
- **Release branches** (`release/*`, `release/**/*`): creation, update, deletion and force push
  restricted to repository admins. The Anthropic federation rule trusts these branches, so nobody
  else may create one.
- **Release tags** (`*-v*`): creation, update, deletion and force push restricted to repository
  admins. The marketplace points users at these tags, so a moved tag changes what they install.

**Actions** (Settings > Actions > General):

- Fork pull request workflows: require approval for all outside contributors.
- Workflow permissions: read repository contents only; Actions cannot approve pull requests.
- Allow actions: only those pinned to a full-length commit SHA.

**Environments:** `release`, with yourself as a required reviewer, limited to tags matching `*-v*`.

**Code security:** secret scanning with push protection, Dependabot alerts, private vulnerability
reporting (SECURITY.md points to it).

**Secrets** (Settings > Secrets and variables > Actions): `CLAN_SYNC_TOKEN` (see External plugins)
and the four federation IDs below. There is no `ANTHROPIC_API_KEY`.

### Claude access for evals: workload identity federation

Evals run in GitHub Actions without a stored API key. The job asks GitHub for an OIDC token for
`https://api.anthropic.com` (`.github/actions/anthropic-federation`), and Claude Code exchanges it
for a short-lived Anthropic token. The Claude Console holds the other half: a service account and
a federation rule (Console > Keys > Workload identity) that accepts a token only when this CEL
condition holds:

```
claims.repository == "nubeninja/clan"
&& claims.repository_owner_id == "87979554"
&& (claims.ref == "refs/heads/main" || claims.ref.startsWith("refs/heads/release/")
    || claims.ref.startsWith("refs/tags/"))
&& (claims.event_name == "push" || claims.event_name == "workflow_dispatch")
```

So only this repository, on `main`, `release/*` or a tag, for a push or a manual run. Fork pull
requests never match, and they get no OIDC token or secrets anyway. Secrets, all repository
secrets: `ANTHROPIC_ORGANIZATION_ID`, `ANTHROPIC_FEDERATION_RULE_ID`,
`ANTHROPIC_SERVICE_ACCOUNT_ID`, `ANTHROPIC_WORKSPACE_ID` (IDs, not credentials). To run the evals
by hand: Actions > CI > Run workflow on `main`, tick `run-evals`. If `claude auth status` in the
job log does not show federation, check the rule and the Console's authentication history.
