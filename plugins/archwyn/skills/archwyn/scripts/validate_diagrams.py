#!/usr/bin/env python3
"""
validate_diagrams.py - Static checks for architecture diagram sources.

Maturity: PRODUCTION-READY static linter (heuristic; it does not replace rendering in the target tool).

Usage:
    python validate_diagrams.py <file-or-directory> [...] [--strict]

Checks
  .mmd / ```mermaid blocks in .md : known diagram type, balanced subgraph/end, edges reference defined
                                    nodes (flowcharts), unlabeled edges (warning), no boundaries (warning)
  .puml / .plantuml               : @startuml/@enduml, balanced braces, relationships reference aliases
  .dsl (Structurizr)              : balanced braces, workspace/model/views blocks, relationship identifiers
  .drawio / .xml (draw.io)        : XML parses, unique ids, parents exist, edge source/target exist
  .yaml / .yml / .json models     : via generate_architecture_diagrams.validate_model
Exit code: 0 clean (warnings allowed), 1 errors (or warnings with --strict).
If the Mermaid CLI (mmdc) is installed, Mermaid files are also test-rendered.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
try:  # defusedxml guards against entity-expansion attacks in untrusted files
    import defusedxml.ElementTree as ET  # type: ignore
except ImportError:  # stdlib expat does not resolve external entities; prefer defusedxml for untrusted input
    import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

MERMAID_TYPES = ("flowchart", "graph", "sequenceDiagram", "classDiagram", "stateDiagram", "stateDiagram-v2",
                 "erDiagram", "gantt", "journey", "C4Context", "C4Container", "C4Component", "C4Dynamic",
                 "C4Deployment", "mindmap", "timeline", "quadrantChart", "gitGraph", "architecture-beta",
                 "block-beta", "sankey-beta", "xychart-beta", "requirementDiagram", "pie", "packet-beta", "kanban")


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")


NODE_DEF = re.compile(r"^\s*([A-Za-z_][\w-]*)\s*(\[\[|\[\(|\(\[|\(\(|\[/|\[\\|\{\{|\[|\(|\{|>)")
EDGE = re.compile(r"(-->|---|-\.->|-\.-|==>|===|--[ox]|<-->|~~~)")


def check_mermaid(text: str, where: str, r: Report):
    body = [l for l in text.splitlines() if l.strip() and not l.strip().startswith("%%")]
    # skip YAML front matter
    if body and body[0].strip() == "---":
        try:
            end = body[1:].index("---") + 1
            body = body[end + 1:]
        except ValueError:
            r.err(where, "unterminated front matter")
            return
    if not body:
        r.err(where, "empty diagram")
        return
    head = body[0].strip().split()[0]
    if head not in MERMAID_TYPES:
        r.err(where, f"unknown Mermaid diagram type '{head}'")
        return
    if head not in ("flowchart", "graph"):
        if head == "sequenceDiagram":
            parts = {m.group(1) for m in re.finditer(r"^\s*(?:participant|actor)\s+(\w+)", text, re.M)}
            for m in re.finditer(r"^\s*(\w+)\s*-[-)x>]+[+-]?\s*(\w+)\s*:", text, re.M):
                for p in m.groups():
                    if parts and p not in parts:
                        r.warn(where, f"sequence participant '{p}' used but not declared")
        return
    depth, defined, subgraphs, refs, unlabeled = 0, set(), 0, [], 0
    for line in body[1:]:
        s = line.strip()
        if s.startswith("subgraph"):
            depth += 1
            subgraphs += 1
            m = re.match(r"subgraph\s+([A-Za-z_][\w-]*)", s)
            if m:
                defined.add(m.group(1))
            continue
        if s == "end":
            depth -= 1
            if depth < 0:
                r.err(where, "'end' without matching 'subgraph'")
                depth = 0
            continue
        if re.match(r"^(classDef|class|style|linkStyle|click|direction)\b", s):
            continue
        if EDGE.search(s):
            # split on arrows, strip labels
            cleaned = re.sub(r"\|[^|]*\|", " ", s)
            cleaned = re.sub(r'--\s*"[^"]*"\s*-->', "-->", cleaned)
            tokens = EDGE.split(cleaned)
            for tok in tokens[::2]:
                tok = tok.strip()
                m = NODE_DEF.match(tok)
                if m:
                    defined.add(m.group(1))
                    refs.append(m.group(1))
                elif re.match(r"^[A-Za-z_][\w-]*$", tok):
                    refs.append(tok)
            if "|" not in s and not re.search(r'--\s*"', s):
                unlabeled += 1
        else:
            m = NODE_DEF.match(s)
            if m:
                defined.add(m.group(1))
            elif re.match(r"^[A-Za-z_][\w-]*$", s):
                defined.add(s)
    if depth != 0:
        r.err(where, f"{depth} 'subgraph' block(s) not closed with 'end'")
    for ref in refs:
        if ref not in defined:
            r.warn(where, f"node '{ref}' is referenced in an edge but has no label definition")
    if unlabeled:
        r.warn(where, f"{unlabeled} edge(s) without a label (say what flows and how)")
    if subgraphs == 0:
        r.warn(where, "no subgraphs: consider showing account/network/trust boundaries")


def check_plantuml(text: str, where: str, r: Report):
    if "@startuml" not in text or "@enduml" not in text:
        r.err(where, "missing @startuml/@enduml")
    if text.count("{") != text.count("}"):
        r.err(where, f"unbalanced braces ({text.count('{')} open, {text.count('}')} close)")
    aliases = set(re.findall(r"\bas\s+([A-Za-z_]\w*)", text))
    aliases |= set(re.findall(r"^\s*(?:Person|System|System_Ext|Container|ContainerDb|ContainerQueue|Component|"
                              r"System_Boundary|Container_Boundary|Boundary|Enterprise_Boundary|Deployment_Node|Node)"
                              r"(?:_Ext)?\(\s*([A-Za-z_]\w*)", text, re.M))
    for m in re.finditer(r"^\s*([A-Za-z_]\w*)\s+[-.=]+>\s+([A-Za-z_]\w*)", text, re.M):
        for a in m.groups():
            if aliases and a not in aliases:
                r.warn(where, f"relationship uses '{a}' which is not a declared alias")
    for m in re.finditer(r"^\s*Rel\w*\(\s*([A-Za-z_]\w*)\s*,\s*([A-Za-z_]\w*)", text, re.M):
        for a in m.groups():
            if a not in aliases:
                r.err(where, f"Rel() references undefined element '{a}'")


def check_structurizr(text: str, where: str, r: Report):
    stripped = re.sub(r'"[^"]*"', '""', text)
    if stripped.count("{") != stripped.count("}"):
        r.err(where, "unbalanced braces")
    for kw in ("workspace", "model", "views"):
        if not re.search(rf"\b{kw}\b", stripped):
            r.err(where, f"missing '{kw}' block")
    ids = set(re.findall(r"^\s*([A-Za-z_][\w]*)\s*=\s*(?:person|softwareSystem|container|component|deploymentNode)",
                         text, re.M))
    hierarchical = "!identifiers hierarchical" in text
    for m in re.finditer(r"^\s*([A-Za-z_][\w.]*)\s*->\s*([A-Za-z_][\w.]*)", text, re.M):
        for ident in m.groups():
            leaf = ident.split(".")[-1] if hierarchical else ident
            if leaf not in ids:
                r.err(where, f"relationship references undefined identifier '{ident}'")


def check_drawio(text: str, where: str, r: Report):
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        r.err(where, f"XML parse error: {exc}")
        return
    cells = root.findall(".//mxCell")
    if not cells:
        if root.find(".//diagram") is not None and (root.find(".//diagram").text or "").strip():
            r.warn(where, "compressed diagram content; cannot inspect (export uncompressed to validate)")
        else:
            r.err(where, "no mxCell elements found")
        return
    ids = [c.get("id") for c in cells]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        r.err(where, f"duplicate cell ids: {sorted(dupes)}")
    idset = set(ids)
    for c in cells:
        p = c.get("parent")
        if p and p not in idset:
            r.err(where, f"cell '{c.get('id')}' has unknown parent '{p}'")
        if c.get("edge") == "1":
            for end in ("source", "target"):
                if c.get(end) and c.get(end) not in idset:
                    r.err(where, f"edge '{c.get('id')}' {end} '{c.get(end)}' does not exist")
            if not c.get("source") or not c.get("target"):
                r.warn(where, f"edge '{c.get('id')}' is not connected at both ends")
            if not (c.get("value") or "").strip():
                r.warn(where, f"edge '{c.get('id')}' has no label")
        if c.get("vertex") == "1" and c.find("mxGeometry") is None:
            r.err(where, f"vertex '{c.get('id')}' has no geometry")


def check_model(path: Path, r: Report):
    from generate_architecture_diagrams import ModelError, load_model, validate_model
    try:
        for w in validate_model(load_model(str(path))):
            r.warn(str(path), w)
    except ModelError as exc:
        r.err(str(path), str(exc))
    except (json.JSONDecodeError, Exception) as exc:  # noqa: BLE001
        r.err(str(path), f"cannot load model: {exc}")


def try_mmdc(text: str, where: str, r: Report):
    if not shutil.which("mmdc"):
        return
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "d.mmd"
        src.write_text(text)
        proc = subprocess.run(["mmdc", "-i", str(src), "-o", str(Path(d) / "d.svg")], capture_output=True, text=True)
        if proc.returncode != 0:
            r.err(where, "mmdc render failed: " + proc.stderr.strip().splitlines()[-1] if proc.stderr else "")


def _looks_like_model(path: Path) -> bool:
    """A diagram model is a YAML/JSON mapping with top-level 'nodes' and 'edges' keys."""
    head = path.read_text(encoding="utf-8", errors="replace")
    return bool(re.search(r'^\s*"?nodes"?\s*:', head, re.M) and re.search(r'^\s*"?edges"?\s*:', head, re.M)) or \
        ('"nodes"' in head and '"edges"' in head)


def check_path(path: Path, r: Report, render: bool):
    suf = path.suffix.lower()
    text = path.read_text(encoding="utf-8", errors="replace") if suf not in (".yaml", ".yml", ".json") else ""
    if suf == ".mmd":
        check_mermaid(text, str(path), r)
        if render:
            try_mmdc(text, str(path), r)
    elif suf == ".md":
        for i, m in enumerate(re.finditer(r"```mermaid\n(.*?)```", text, re.S), start=1):
            check_mermaid(m.group(1), f"{path} [mermaid block {i}]", r)
        for i, m in enumerate(re.finditer(r"```plantuml\n(.*?)```", text, re.S), start=1):
            check_plantuml(m.group(1), f"{path} [plantuml block {i}]", r)
    elif suf in (".puml", ".plantuml"):
        check_plantuml(text, str(path), r)
    elif suf == ".dsl":
        check_structurizr(text, str(path), r)
    elif suf in (".drawio", ".xml") and "mxfile" in text[:500] or suf == ".drawio":
        check_drawio(text, str(path), r)
    elif suf in (".yaml", ".yml", ".json") and _looks_like_model(path):
        check_model(path, r)
    else:
        return False
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--no-render", action="store_true", help="skip mmdc rendering even if installed")
    a = ap.parse_args(argv)
    r = Report()
    checked = 0
    for p in a.paths:
        p = Path(p)
        files = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file())
        for f in files:
            if check_path(f, r, not a.no_render):
                checked += 1
    for w in r.warnings:
        print("WARNING:", w)
    for e in r.errors:
        print("ERROR:  ", e)
    print(f"Checked {checked} file(s): {len(r.errors)} error(s), {len(r.warnings)} warning(s)")
    return 1 if r.errors or (a.strict and r.warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
