#!/usr/bin/env python3
"""Repo-level checks for the armory marketplace.

Run from anywhere: python3 scripts/check_repo.py
Exits 1 and lists every problem if a check fails. Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
ROOT_README = ROOT / "README.md"


def frontmatter(text: str) -> dict[str, str]:
    """Return top-level `key: value` pairs from a YAML frontmatter block."""
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        m = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2).strip().strip('"')
    return fields


def check() -> list[str]:
    errors: list[str] = []
    marketplace = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
    readme = ROOT_README.read_text(encoding="utf-8")
    names = [p["name"] for p in marketplace.get("plugins", [])]
    if len(names) != len(set(names)):
        errors.append("marketplace.json: plugin names are not unique")

    for entry in marketplace.get("plugins", []):
        name = entry["name"]
        source = entry.get("source")
        if source != f"./plugins/{name}":
            errors.append(f"{name}: source must be ./plugins/{name}, got {source!r}")
            continue
        plugin_dir = ROOT / source
        manifest_path = plugin_dir / ".claude-plugin" / "plugin.json"
        if not manifest_path.is_file():
            errors.append(f"{name}: missing {manifest_path.relative_to(ROOT)}")
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("name") != name:
            errors.append(f"{name}: plugin.json name is {manifest.get('name')!r}")
        if manifest.get("version") != entry.get("version"):
            errors.append(
                f"{name}: marketplace version {entry.get('version')} != plugin.json {manifest.get('version')}"
            )
        if (plugin_dir / ".claude-plugin" / "marketplace.json").exists():
            errors.append(f"{name}: plugins must not ship their own marketplace.json")
        if not (plugin_dir / "README.md").is_file():
            errors.append(f"{name}: missing plugin README.md")
        if f"**{name}**" not in readme:
            errors.append(f"README.md: catalogue has no row for **{name}**")

        for skill_md in sorted(plugin_dir.glob("skills/*/SKILL.md")):
            skill_dir = skill_md.parent
            rel = skill_dir.relative_to(ROOT)
            fm = frontmatter(skill_md.read_text(encoding="utf-8"))
            skill_name = fm.get("name") or skill_dir.name
            if not fm.get("description"):
                errors.append(f"{rel}/SKILL.md: frontmatter needs name and description")
            if not (skill_dir / "README.md").is_file():
                errors.append(f"{rel}: missing README.md (copy templates/skill/README.md)")
            if f"`/{name}:{skill_name}`" not in readme:
                errors.append(f"README.md: command table has no `/{name}:{skill_name}`")

        for command in sorted(plugin_dir.glob("commands/*.md")):
            if f"`/{name}:{command.stem}`" not in readme:
                errors.append(f"README.md: command table has no `/{name}:{command.stem}`")

    return errors


def main() -> int:
    errors = check()
    for err in errors:
        print(f"error: {err}")
    if errors:
        print(f"{len(errors)} problem(s) found")
        return 1
    print("armory repo checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
