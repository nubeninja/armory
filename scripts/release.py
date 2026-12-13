#!/usr/bin/env python3
"""Release helper for the clan marketplace: one plugin is one release.

    python3 scripts/release.py status                   every plugin: version, last tag, unreleased changes
    python3 scripts/release.py bump <plugin> 0.2.0      set the version everywhere, pin the marketplace, close the CHANGELOG section
    python3 scripts/release.py check <plugin>-v0.2.0    the tag matches every version, the pin and the CHANGELOG
    python3 scripts/release.py notes <plugin>-v0.2.0    release notes: CHANGELOG section, changes since the last tag, install commands
    python3 scripts/release.py parse-tag <tag>          plugin=, version= and prerelease= lines (for $GITHUB_OUTPUT)

Tags are `<plugin>-vX.Y.Z`, or `<plugin>-vX.Y.Z-(alpha|beta|rc).N` for a pre-release.

The version lives in .claude-plugin/plugin.json (what Claude Code compares to decide whether an
installed plugin is out of date) and in the plugin's entry in the root marketplace.json. It is
repeated in every skill's SKILL.md `metadata.version` and README `**Version:**` line.

A released plugin's marketplace entry pins its source to its release tag, so users install the
tagged release and never an unreleased commit on main:

    "source": {"source": "git-subdir", "url": "https://github.com/nubeninja/clan.git",
               "path": "plugins/gitops", "ref": "gitops-v0.2.0"}

A plugin that has never been released keeps `"source": "./plugins/<name>"` until its first
`bump`. See docs/RELEASING.md. Standard library only.
"""

from __future__ import annotations

import datetime as _dt
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
REPO = "nubeninja/clan"
REPO_URL = f"https://github.com/{REPO}.git"
MARKETPLACE_NAME = "clan"

SEMVER = r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-(alpha|beta|rc)\.(0|[1-9]\d*))?"
VERSION_RE = re.compile(rf"^{SEMVER}$")
TAG_RE = re.compile(rf"^(?P<plugin>[a-z0-9][a-z0-9-]*?)-v(?P<version>{SEMVER})$")
UNRELEASED = "## [Unreleased]"


# ---------------------------------------------------------------- reading

def parse_version(version: str) -> re.Match:
    m = VERSION_RE.match(version)
    if not m:
        raise ValueError(f"{version!r} is not X.Y.Z or X.Y.Z-(alpha|beta|rc).N")
    return m


def is_prerelease(version: str) -> bool:
    return parse_version(version).group(4) is not None


def version_key(version: str) -> tuple:
    """Sort key: 1.0.0-alpha.1 < 1.0.0-beta.1 < 1.0.0-rc.1 < 1.0.0."""
    m = parse_version(version)
    pre = {"alpha": 0, "beta": 1, "rc": 2}.get(m.group(4) or "", 3)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), pre, int(m.group(5) or 0))


def parse_tag(tag: str) -> tuple[str, str]:
    """`gitops-v0.2.0` -> ("gitops", "0.2.0")."""
    m = TAG_RE.match(tag.removeprefix("refs/tags/"))
    if not m:
        raise ValueError(f"tag {tag!r} must look like <plugin>-v1.2.3 or <plugin>-v1.2.3-beta.1")
    return m.group("plugin"), m.group("version")


def tag_for(plugin: str, version: str) -> str:
    return f"{plugin}-v{version}"


def load_marketplace() -> dict:
    return json.loads(MARKETPLACE.read_text(encoding="utf-8"))


def is_external(entry: dict) -> bool:
    """A plugin that lives in its own repo and is listed here by a pinned GitHub source."""
    source = entry.get("source")
    return isinstance(source, dict) and source.get("source") == "github"


def plugin_names() -> list[str]:
    """Plugins that live in this repo (external ones are released from their own repos)."""
    return [p["name"] for p in load_marketplace().get("plugins", []) if not is_external(p)]


def external_names() -> list[str]:
    return [p["name"] for p in load_marketplace().get("plugins", []) if is_external(p)]


def entry_for(market: dict, plugin: str) -> dict:
    entry = next((p for p in market.get("plugins", []) if p.get("name") == plugin), None)
    if entry is None:
        raise ValueError(f"marketplace.json does not list the plugin {plugin!r}")
    return entry


def plugin_dir(plugin: str) -> Path:
    return ROOT / "plugins" / plugin


def manifest_path(plugin: str) -> Path:
    return plugin_dir(plugin) / ".claude-plugin" / "plugin.json"


def changelog_path(plugin: str) -> Path:
    return plugin_dir(plugin) / "CHANGELOG.md"


def plugin_version(plugin: str) -> str:
    return json.loads(manifest_path(plugin).read_text(encoding="utf-8"))["version"]


def local_source(plugin: str) -> str:
    return f"./plugins/{plugin}"


def pinned_source(plugin: str, version: str) -> dict:
    """The marketplace source of a released plugin: its folder in this repo at its release tag."""
    return {"source": "git-subdir", "url": REPO_URL, "path": f"plugins/{plugin}", "ref": tag_for(plugin, version)}


def is_pinned(source) -> bool:
    return isinstance(source, dict) and source.get("source") == "git-subdir"


def source_problems(plugin: str, source, version: str) -> list[str]:
    """A source is either unreleased (./plugins/<name>) or pinned to the tag of the current version."""
    if source == local_source(plugin):
        return []
    want = pinned_source(plugin, version)
    if source == want:
        return []
    if is_pinned(source):
        return [
            f"{plugin}: marketplace pins {source.get('ref')!r} but the version is {version}; "
            f"run `python3 scripts/release.py bump {plugin} {version}`"
            if {k: v for k, v in source.items() if k != "ref"} == {k: v for k, v in want.items() if k != "ref"}
            else f"{plugin}: marketplace source should be {json.dumps(want)}"
        ]
    return [f"{plugin}: marketplace source must be {local_source(plugin)!r} (unreleased) or {json.dumps(want)}"]


# Version fields some plugins carry in other files: (path inside the plugin, regex with one group).
EXTRA_VERSION_FIELDS: dict[str, list[tuple[str, str]]] = {}
SKILL_MD_VERSION = r'^\s+version:\s*"([^"]+)"'                 # metadata.version in the frontmatter
SKILL_README_VERSION = r"\*\*Version:\*\*\s*([0-9][^\s]*)"      # "**Version:** 0.1.0" in skills/<skill>/README.md


def version_fields(plugin: str) -> list[tuple[str, str]]:
    """Every (path inside the plugin, regex) that repeats the version; a file without the field is skipped."""
    fields = list(EXTRA_VERSION_FIELDS.get(plugin, []))
    for skill_md in sorted(plugin_dir(plugin).glob("skills/*/SKILL.md")):
        fields.append((str(skill_md.relative_to(plugin_dir(plugin))), SKILL_MD_VERSION))
        readme = skill_md.with_name("README.md")
        if readme.is_file():
            fields.append((str(readme.relative_to(plugin_dir(plugin))), SKILL_README_VERSION))
    return fields


def _find_version(path: Path, pattern: str) -> re.Match | None:
    text = path.read_text(encoding="utf-8")
    if path.name == "SKILL.md":  # only look inside the frontmatter
        fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        return re.search(pattern, fm.group(0), re.M) if fm else None
    return re.search(pattern, text, re.M)


def extra_versions(plugin: str) -> dict[str, str | None]:
    """Version found in each extra field; package.json-style fields must exist, skill fields are optional."""
    found = {}
    required = {rel for rel, _ in EXTRA_VERSION_FIELDS.get(plugin, [])}
    for rel, pattern in version_fields(plugin):
        m = _find_version(plugin_dir(plugin) / rel, pattern)
        if m or rel in required:
            found[rel] = m.group(1) if m else None
    return found


def version_problems(plugin: str) -> list[str]:
    """Every way this plugin's version fields and marketplace source disagree or are malformed."""
    version = plugin_version(plugin)
    try:
        parse_version(version)
    except ValueError as exc:
        return [f"{plugin}: plugin.json version {exc}"]
    entry = entry_for(load_marketplace(), plugin)
    problems = []
    if entry.get("version") != version:
        problems.append(f"{plugin}: marketplace version {entry.get('version')!r} != plugin.json {version!r}")
    for rel, found in extra_versions(plugin).items():
        if found != version:
            problems.append(f"{plugin}: {rel} version {found!r} != plugin.json {version!r}")
    problems += source_problems(plugin, entry.get("source"), version)
    return problems


def changelog_section(plugin: str, version: str) -> str | None:
    path = changelog_path(plugin)
    if not path.is_file():
        return None
    m = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", path.read_text(encoding="utf-8"), re.S | re.M)
    return m.group(1).strip() if m else None


def unreleased_notes(plugin: str) -> str:
    path = changelog_path(plugin)
    if not path.is_file():
        return ""
    m = re.search(r"^## \[Unreleased\][^\n]*\n(.*?)(?=^## \[|\Z)", path.read_text(encoding="utf-8"), re.S | re.M)
    return m.group(1).strip() if m else ""


def dependents(plugin: str) -> list[str]:
    """Bundles whose dependencies list this plugin."""
    out = []
    for name in plugin_names():
        data = json.loads(manifest_path(name).read_text(encoding="utf-8"))
        deps = [d if isinstance(d, str) else d.get("name") for d in data.get("dependencies", [])]
        if plugin in deps:
            out.append(name)
    return out


# ---------------------------------------------------------------- git

def git(*args: str) -> str:
    try:
        out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return ""
    return out.stdout.strip()


def plugin_tags(plugin: str) -> list[str]:
    """This plugin's release tags, newest version first."""
    tags = []
    for tag in git("tag", "--list", f"{plugin}-v*").splitlines():
        try:
            name, version = parse_tag(tag)
        except ValueError:
            continue
        if name == plugin:
            tags.append((version_key(version), tag))
    return [t for _, t in sorted(tags, reverse=True)]


def previous_tag(plugin: str, version: str) -> str | None:
    key = version_key(version)
    older = [t for t in plugin_tags(plugin) if version_key(parse_tag(t)[1]) < key]
    return older[0] if older else None


def changes_between(plugin: str, start: str | None, end: str) -> list[str]:
    """One line per commit that touched plugins/<plugin> in start..end (all history if no start)."""
    rng = f"{start}..{end}" if start else end
    return [line for line in git("log", "--no-merges", "--format=%s", rng, "--", f"plugins/{plugin}").splitlines() if line]


# ---------------------------------------------------------------- commands

def cmd_status() -> int:
    rows = [("plugin", "version", "source", "last tag", "commits since", "unreleased notes")]
    for name in plugin_names():
        version = plugin_version(name)
        source = entry_for(load_marketplace(), name).get("source")
        tags = plugin_tags(name)
        last = tags[0] if tags else "-"
        since = len(changes_between(name, tags[0], "HEAD")) if tags else len(changes_between(name, None, "HEAD"))
        notes = "yes" if unreleased_notes(name) else "-"
        rows.append((name, version, "pinned" if is_pinned(source) else "local", last, str(since), notes))
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    for row in rows:
        print("  ".join(cell.ljust(w) for cell, w in zip(row, widths)).rstrip())
    return 0


def cmd_check(tag: str) -> int:
    problems = []
    try:
        plugin, version = parse_tag(tag)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if plugin not in plugin_names():
        print(f"error: {plugin!r} is not a plugin in marketplace.json", file=sys.stderr)
        return 1
    if plugin_version(plugin) != version:
        problems.append(
            f"tag {tag} but plugin.json version is {plugin_version(plugin)!r}: run `python3 scripts/release.py bump {plugin} {version}`"
        )
    problems += version_problems(plugin)
    source = entry_for(load_marketplace(), plugin).get("source")
    if source != pinned_source(plugin, version):
        problems.append(f"{plugin}: marketplace.json must pin {tag} before release: run `python3 scripts/release.py bump {plugin} {version}`")
    if not changelog_section(plugin, version):
        problems.append(f"plugins/{plugin}/CHANGELOG.md has no '## [{version}]' section with content")
    for p in dict.fromkeys(problems):
        print(f"error: {p}", file=sys.stderr)
    if not problems:
        kind = "pre-release" if is_prerelease(version) else "release"
        print(f"ok: {tag} matches plugin.json, marketplace.json (version and pin) and the CHANGELOG ({kind})")
    return 1 if problems else 0


def cmd_notes(tag: str) -> int:
    plugin, version = parse_tag(tag)
    section = changelog_section(plugin, version)
    if not section:
        print(f"error: no '## [{version}]' section in plugins/{plugin}/CHANGELOG.md", file=sys.stderr)
        return 1
    out = [section, ""]
    prev = previous_tag(plugin, version)
    end = tag if git("rev-parse", "-q", "--verify", f"refs/tags/{tag}") else "HEAD"
    changes = changes_between(plugin, prev, end)
    if changes:
        out += [f"### Commits since {prev}" if prev else "### Commits", ""]
        out += [f"- {c}" for c in changes]
        out.append("")
    out += [
        "### Install or update",
        "",
        "```",
        f"/plugin marketplace add {REPO}",
        f"/plugin install {plugin}@{MARKETPLACE_NAME}",
        "```",
        "",
        f"Already installed: `/plugin marketplace update {MARKETPLACE_NAME}`, then `/reload-plugins`.",
        f"Verify the archive: `gh attestation verify {tag}.tar.gz --repo {REPO}`",
    ]
    if prev:
        out += ["", f"**Full diff:** https://github.com/{REPO}/compare/{prev}...{tag}"]
    print("\n".join(out))
    return 0


def cmd_bump(plugin: str, version: str) -> int:
    parse_version(version)
    if plugin not in plugin_names():
        raise ValueError(f"{plugin!r} is not a plugin in marketplace.json")
    current = plugin_version(plugin)
    tags = plugin_tags(plugin)
    if version_key(version) < version_key(current):
        raise ValueError(f"{version} is older than the current version {current}")
    if version == current and tag_for(plugin, version) in tags:
        raise ValueError(f"{tag_for(plugin, version)} already exists; pick a new version")

    path = manifest_path(plugin)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["version"] = version
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    required = {rel for rel, _ in EXTRA_VERSION_FIELDS.get(plugin, [])}
    for rel, pattern in version_fields(plugin):
        f = plugin_dir(plugin) / rel
        m = _find_version(f, pattern)
        if not m:
            if rel in required:
                raise ValueError(f"plugins/{plugin}/{rel}: no version field found")
            continue
        text = f.read_text(encoding="utf-8")
        f.write_text(text[: m.start(1)] + version + text[m.end(1):], encoding="utf-8")

    market = load_marketplace()
    entry = entry_for(market, plugin)
    entry["version"] = version
    entry["source"] = pinned_source(plugin, version)
    MARKETPLACE.write_text(json.dumps(market, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    log_path = changelog_path(plugin)
    if not log_path.is_file():
        raise ValueError(f"plugins/{plugin}/CHANGELOG.md is missing")
    log = log_path.read_text(encoding="utf-8")
    if f"## [{version}]" not in log:
        today = _dt.date.today().isoformat()
        log = log.replace(f"{UNRELEASED}\n", f"{UNRELEASED}\n\n## [{version}] - {today}\n", 1)
        log_path.write_text(log, encoding="utf-8")

    tag = tag_for(plugin, version)
    print(f"{plugin} set to {version}, marketplace pinned to {tag}; the Unreleased notes now sit under [{version}].")
    if not changelog_section(plugin, version):
        print(f"warning: plugins/{plugin}/CHANGELOG.md has nothing under [{version}] yet; write the notes before you commit.")
    bundles = dependents(plugin)
    if bundles:
        print(f"Bundles that depend on {plugin}: {', '.join(bundles)}. Bump them too if this release changes what they install.")
    print(
        f"Review the CHANGELOG, commit (`release({plugin}): v{version}`), open a PR into main and merge it, then tag main at once\n"
        f"(installs of {plugin} fail until the tag exists): git tag -s {tag} -m \"{plugin} v{version}\" && git push origin {tag}"
    )
    return 0


def cmd_parse_tag(tag: str) -> int:
    plugin, version = parse_tag(tag)
    print(f"plugin={plugin}")
    print(f"version={version}")
    print(f"prerelease={'true' if is_prerelease(version) else 'false'}")
    return 0


def main(argv: list[str]) -> int:
    commands = {"check": cmd_check, "notes": cmd_notes, "parse-tag": cmd_parse_tag}
    try:
        if argv == ["status"]:
            return cmd_status()
        if len(argv) == 2 and argv[0] in commands:
            return commands[argv[0]](argv[1])
        if len(argv) == 3 and argv[0] == "bump":
            return cmd_bump(argv[1], argv[2])
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
