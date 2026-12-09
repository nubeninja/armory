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
ROLES = {"architect", "devops", "sre", "qa", "security"}
LIFECYCLES = {"plan", "build", "run"}
ALL_BUNDLE = "all-pack"


def frontmatter(text: str) -> dict[str, str]:
    """Return `key: value` pairs from a YAML frontmatter block.

    Keys nested one level under a parent (as in `metadata:`) are returned
    as `parent.key`.
    """
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    fields: dict[str, str] = {}
    parent = None
    for line in match.group(1).splitlines():
        top = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        nested = re.match(r"^\s+([A-Za-z][\w-]*):\s*(.*)$", line)
        if top:
            value = top.group(2).strip().strip('"')
            fields[top.group(1)] = value
            parent = top.group(1) if not value else None
        elif nested and parent:
            fields[f"{parent}.{nested.group(1)}"] = nested.group(2).strip().strip('"')
    return fields


def check() -> list[str]:
    errors: list[str] = []
    marketplace = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
    readme = ROOT_README.read_text(encoding="utf-8")
    names = [p["name"] for p in marketplace.get("plugins", [])]
    bundles: dict[str, list[str]] = {}
    skill_plugins: list[str] = []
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
            errors.append(f"README.md: catalogue or bundle table has no row for **{name}**")

        deps = [d if isinstance(d, str) else d.get("name", "") for d in manifest.get("dependencies", [])]
        has_components = any((plugin_dir / d).exists() for d in ("skills", "commands", "agents"))
        if deps and not has_components:
            bundles[name] = deps
            if not name.endswith("-pack"):
                errors.append(f"{name}: bundle names end in -pack")
            for dep in deps:
                if dep not in names:
                    errors.append(f"{name}: dependency {dep!r} is not in marketplace.json")
            continue
        skill_plugins.append(name)

        for skill_md in sorted(plugin_dir.glob("skills/*/SKILL.md")):
            skill_dir = skill_md.parent
            rel = skill_dir.relative_to(ROOT)
            fm = frontmatter(skill_md.read_text(encoding="utf-8"))
            skill_name = fm.get("name") or skill_dir.name
            if not fm.get("description"):
                errors.append(f"{rel}/SKILL.md: frontmatter needs name and description")
            if fm.get("metadata.role") not in ROLES:
                errors.append(f"{rel}/SKILL.md: metadata.role must be one of {sorted(ROLES)}")
            if fm.get("metadata.lifecycle") not in LIFECYCLES:
                errors.append(f"{rel}/SKILL.md: metadata.lifecycle must be one of {sorted(LIFECYCLES)}")
            if "metadata.version" in fm and fm["metadata.version"] != manifest.get("version"):
                errors.append(f"{rel}/SKILL.md: metadata.version {fm['metadata.version']} != plugin.json {manifest.get('version')}")
            if not (skill_dir / "README.md").is_file():
                errors.append(f"{rel}: missing README.md (copy templates/skill/README.md)")
            if f"`/{name}:{skill_name}`" not in readme:
                errors.append(f"README.md: command table has no `/{name}:{skill_name}`")

        for command in sorted(plugin_dir.glob("commands/*.md")):
            if f"`/{name}:{command.stem}`" not in readme:
                errors.append(f"README.md: command table has no `/{name}:{command.stem}`")

    if ALL_BUNDLE in bundles:
        missing = sorted(set(skill_plugins) - set(bundles[ALL_BUNDLE]))
        if missing:
            errors.append(f"{ALL_BUNDLE}: add {missing} to its dependencies")
    else:
        errors.append(f"marketplace.json: missing the {ALL_BUNDLE} bundle")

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
