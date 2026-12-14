#!/usr/bin/env python3
"""Work out which plugins a change touches, so CI tests only those.

    python3 scripts/ci_plan.py <base-ref>        plugins changed between <base-ref> and HEAD
    python3 scripts/ci_plan.py --all             every plugin

Prints `plugins=<json list>` and `has_plugins=true|false` for $GITHUB_OUTPUT.

A plugin is planned when a file under plugins/<name>/ changed, or when its own entry in the root
.claude-plugin/marketplace.json changed (so bumping one plugin does not retest the others).
A change to shared CI (scripts/, templates/, .github/workflows/plugin-ci.yml or ci.yml,
.github/tools/, .github/actions/) plans every plugin. If the base cannot be compared (first push, force push,
shallow history), every plugin is planned. Standard library only.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ".claude-plugin/marketplace.json"
SHARED = (
    "scripts/",
    "templates/",
    ".github/tools/",
    ".github/actions/",
    ".github/workflows/ci.yml",
    ".github/workflows/plugin-ci.yml",
)


def git(*args: str) -> str | None:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


def all_plugins() -> list[str]:
    """Plugins that live in this repo; external ones (a "github" source) are tested in their own repos."""
    market = json.loads((ROOT / MARKETPLACE).read_text(encoding="utf-8"))
    return [p["name"] for p in market["plugins"] if not (isinstance(p.get("source"), dict) and p["source"].get("source") == "github")]


def entries(text: str | None) -> dict[str, str]:
    if not text:
        return {}
    try:
        return {p["name"]: json.dumps(p, sort_keys=True) for p in json.loads(text).get("plugins", [])}
    except (ValueError, KeyError, AttributeError):
        return {}


def plan(base: str) -> list[str]:
    names = all_plugins()
    if not base or set(base) == {"0"} or git("cat-file", "-e", f"{base}^{{commit}}") is None:
        return names
    diff = git("diff", "--name-only", f"{base}...HEAD") if git("merge-base", base, "HEAD") else None
    if diff is None:
        diff = git("diff", "--name-only", base, "HEAD")
    if diff is None:
        return names
    changed: set[str] = set()
    for path in diff.splitlines():
        if path.startswith(SHARED):
            return names
        if path.startswith("plugins/"):
            changed.add(path.split("/")[1])
        elif path == MARKETPLACE:
            before, after = entries(git("show", f"{base}:{MARKETPLACE}")), entries((ROOT / MARKETPLACE).read_text(encoding="utf-8"))
            changed |= {n for n in after if before.get(n) != after[n]}
    return [n for n in names if n in changed]  # external plugins are never planned


def main(argv: list[str]) -> int:
    if argv == ["--all"]:
        plugins = all_plugins()
    elif len(argv) == 1:
        plugins = plan(argv[0])
    else:
        print(__doc__, file=sys.stderr)
        return 2
    print(f"plugins={json.dumps(plugins)}")
    print(f"has_plugins={'true' if plugins else 'false'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
