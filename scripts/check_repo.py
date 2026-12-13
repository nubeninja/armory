#!/usr/bin/env python3
"""Repo-level checks for the clan marketplace.

Run from anywhere: python3 scripts/check_repo.py
Check one plugin's eval cases only: python3 scripts/check_repo.py --evals-only plugins/<name>
Checks versions, marketplace sources (local or pinned to the release tag), CHANGELOGs,
skill READMEs and the README tables. Exits 1 and lists every problem if a check fails.
Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import release

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
ROOT_README = ROOT / "README.md"
ROLES = {"architect", "devops", "sre", "qa", "security", "compliance"}
LIFECYCLES = {"plan", "build", "run"}
ALL_BUNDLE = "all-pack"
MAX_DESCRIPTION = 400  # characters; longer descriptions trigger less reliably
MIN_EVAL_CASES = 3  # per skill plugin: at least one per mode, plus a routing case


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


def check_evals(plugin_dir: Path) -> list[str]:
    """Every eval case under evals/ has case.yaml, a non-empty prompt.md and graders/*.md."""
    errors: list[str] = []
    evals = plugin_dir / "evals"
    if not evals.is_dir():
        return errors
    for case in sorted(evals.glob("**/case.yaml")):
        case_dir = case.parent
        if "results" in case_dir.relative_to(evals).parts:
            continue
        rel = case_dir.relative_to(ROOT)
        prompt = case_dir / "prompt.md"
        if not prompt.is_file() or not prompt.read_text(encoding="utf-8").strip():
            errors.append(f"{rel}: eval case needs a non-empty prompt.md")
        if not list((case_dir / "graders").glob("*.md")):
            errors.append(f"{rel}: eval case needs at least one graders/*.md")
    return errors


EXTERNAL_SOURCE = re.compile(r"^[A-Za-z0-9-]+/[A-Za-z0-9._-]+$")


def check_external(entry: dict, readme: str) -> list[str]:
    """A plugin from its own repo: pinned to a release tag that matches its version, no local copy."""
    name, source = entry["name"], entry["source"]
    errors = []
    if set(source) != {"source", "repo", "ref"} or not EXTERNAL_SOURCE.match(str(source.get("repo", ""))):
        errors.append(f"{name}: external source must be {{\"source\": \"github\", \"repo\": \"owner/name\", \"ref\": \"v<version>\"}}")
    version = entry.get("version", "")
    try:
        release.parse_version(version)
    except ValueError as exc:
        errors.append(f"{name}: marketplace version {exc}")
    if source.get("ref") != f"v{version}":
        errors.append(f"{name}: external ref {source.get('ref')!r} does not match version {version!r}; run python3 scripts/sync_external.py")
    if (ROOT / "plugins" / name).exists():
        errors.append(f"{name}: is external (github source) but plugins/{name}/ also exists; keep one home")
    if f"**{name}**" not in readme:
        errors.append(f"README.md: catalogue has no row for **{name}**")
    return errors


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
        if release.is_external(entry):
            errors.extend(check_external(entry, readme))
            skill_plugins.append(name)
            continue
        plugin_dir = ROOT / "plugins" / name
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
        errors.extend(release.source_problems(name, entry.get("source"), manifest.get("version", "")))
        changelog = plugin_dir / "CHANGELOG.md"
        if not changelog.is_file():
            errors.append(f"{name}: missing CHANGELOG.md (copy templates/CHANGELOG.md)")
        elif release.UNRELEASED not in changelog.read_text(encoding="utf-8"):
            errors.append(f"{name}: CHANGELOG.md needs a '{release.UNRELEASED}' section")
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
        errors.extend(check_evals(plugin_dir))
        cases = [c for c in plugin_dir.glob("evals/**/case.yaml") if "results" not in c.relative_to(plugin_dir).parts]
        if len(cases) < MIN_EVAL_CASES:
            errors.append(f"{name}: has {len(cases)} eval case(s); add at least {MIN_EVAL_CASES} (one per mode, plus a routing case)")

        for skill_md in sorted(plugin_dir.glob("skills/*/SKILL.md")):
            skill_dir = skill_md.parent
            rel = skill_dir.relative_to(ROOT)
            fm = frontmatter(skill_md.read_text(encoding="utf-8"))
            skill_name = fm.get("name") or skill_dir.name
            description = fm.get("description", "")
            if not description:
                errors.append(f"{rel}/SKILL.md: frontmatter needs name and description")
            elif len(description) > MAX_DESCRIPTION:
                errors.append(f"{rel}/SKILL.md: description is {len(description)} characters; keep it under {MAX_DESCRIPTION}")
            elif not re.search(r"\bUse (when|for)\b", description):
                errors.append(f"{rel}/SKILL.md: description should say when to use the skill (\"Use when ...\")")
            if not fm.get("argument-hint"):
                errors.append(f"{rel}/SKILL.md: add an argument-hint so autocomplete shows how to call /{name}:{skill_name}")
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
    if len(sys.argv) == 3 and sys.argv[1] == "--evals-only":
        errors = check_evals(Path(sys.argv[2]).resolve())
    else:
        errors = check()
    for err in errors:
        print(f"error: {err}")
    if errors:
        print(f"{len(errors)} problem(s) found")
        return 1
    print("clan repo checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
