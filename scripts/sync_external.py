#!/usr/bin/env python3
"""Keep external plugins on their latest release.

Some plugins live in their own repos (for example nubeninja/gaugeloom). Clan lists them in
.claude-plugin/marketplace.json by a GitHub source pinned to a release tag:

    "source": {"source": "github", "repo": "nubeninja/gaugeloom", "ref": "v0.2.0"}

This script finds each one's newest release tag `vX.Y.Z` (pre-releases only while the pinned
version is itself a pre-release), reads that tag's .claude-plugin/plugin.json to confirm the
version, and moves the pin and version there. Each move is noted in the root CHANGELOG.md.

    python3 scripts/sync_external.py            update marketplace.json and CHANGELOG.md
    python3 scripts/sync_external.py --check    only report; exit 1 if anything is behind

The sync-external workflow runs it daily (and when a plugin repo sends a repository_dispatch)
and opens a pull request with the result. Standard library only.
"""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import release

CHANGELOG = release.ROOT / "CHANGELOG.md"
SECTION = "### External plugins"


def remote_tags(repo: str) -> list[str]:
    out = subprocess.run(
        ["git", "ls-remote", "--tags", "--refs", f"https://github.com/{repo}.git"],
        capture_output=True, text=True, check=True, timeout=60,
    ).stdout
    return [line.split("refs/tags/", 1)[1] for line in out.splitlines() if "refs/tags/" in line]


def remote_manifest(repo: str, ref: str) -> dict:
    url = f"https://raw.githubusercontent.com/{repo}/{ref}/.claude-plugin/plugin.json"
    with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310 (fixed https host)
        return json.loads(resp.read().decode("utf-8"))


def newest(tags: list[str], current: str) -> str | None:
    """Newest vX.Y.Z tag; pre-releases count only while the current version is a pre-release."""
    allow_pre = release.is_prerelease(current)
    best = None
    for tag in tags:
        if not tag.startswith("v"):
            continue
        try:
            key = release.version_key(tag[1:])
        except ValueError:
            continue
        if release.is_prerelease(tag[1:]) and not allow_pre:
            continue
        if best is None or key > best[0]:
            best = (key, tag)
    return best[1] if best else None


def note_in_changelog(lines: list[str]) -> None:
    text = CHANGELOG.read_text(encoding="utf-8")
    head = f"{release.UNRELEASED}\n"
    start = text.index(head) + len(head)
    end = text.find("\n## ", start)
    end = len(text) if end == -1 else end
    unreleased = text[start:end]
    bullets = "".join(f"- {line}\n" for line in lines)
    if SECTION in unreleased:
        at = start + unreleased.index(SECTION) + len(SECTION) + 2
        text = text[:at] + bullets + text[at:]
    else:
        text = text[:end].rstrip("\n") + f"\n\n{SECTION}\n\n{bullets}" + text[end:]
    CHANGELOG.write_text(text, encoding="utf-8")


def sync(check_only: bool) -> int:
    market = release.load_marketplace()
    moved, problems = [], []
    for entry in market.get("plugins", []):
        if not release.is_external(entry):
            continue
        name, repo = entry["name"], entry["source"]["repo"]
        current = entry.get("version", "0.0.0")
        try:
            tag = newest(remote_tags(repo), current)
        except (OSError, subprocess.SubprocessError) as exc:
            problems.append(f"{name}: cannot list tags of {repo}: {exc}")
            continue
        if not tag or release.version_key(tag[1:]) <= release.version_key(current):
            print(f"{name}: up to date at {current}")
            continue
        try:
            version = remote_manifest(repo, tag).get("version")
        except (OSError, ValueError) as exc:
            problems.append(f"{name}: cannot read plugin.json at {repo}@{tag}: {exc}")
            continue
        if version != tag[1:]:
            problems.append(f"{name}: {repo}@{tag} has plugin.json version {version!r}; not moving the pin")
            continue
        print(f"{name}: {current} -> {version} ({repo}@{tag})")
        moved.append(f"{name} {current} -> {version} ([release](https://github.com/{repo}/releases/tag/{tag}))")
        entry["source"]["ref"] = tag
        entry["version"] = version
    for p in problems:
        print(f"warning: {p}", file=sys.stderr)
    if check_only:
        return 1 if moved else 0
    if moved:
        release.MARKETPLACE.write_text(json.dumps(market, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        note_in_changelog(moved)
    return 0


def main(argv: list[str]) -> int:
    if argv not in ([], ["--check"]):
        print(__doc__, file=sys.stderr)
        return 2
    return sync(check_only=argv == ["--check"])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
