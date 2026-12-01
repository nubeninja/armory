#!/usr/bin/env python3
"""
generate_architecture_diagrams.py - One architecture model in, four diagram formats out.

Maturity: PRODUCTION-READY utility (layout of the draw.io output is a simple grid; refine in diagrams.net).

Usage:
    python generate_architecture_diagrams.py model.yaml --out diagrams/ [--formats mermaid,plantuml,structurizr,drawio]
    python generate_architecture_diagrams.py --example > model.yaml

Model (YAML or JSON):
    title: str
    direction: LR | TB                       (default LR)
    groups: [{id, label, parent?, kind?}]    kind: account|region|network|subnet|trust|cluster|generic
    nodes:  [{id, label, tech?, group?, kind?, description?}]
            kind: service|database|queue|person|external|storage|firewall
    edges:  [{from, to, label, tech?, style?}]   style: sync|async|data

Outputs (named after the model file): <name>.mmd, <name>.puml, <name>.dsl, <name>.drawio
The generator refuses models with dangling references, because a diagram that silently drops an
element misrepresents the architecture.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

NODE_KINDS = {"service", "database", "queue", "person", "external", "storage", "firewall"}
GROUP_KINDS = {"account", "region", "network", "subnet", "trust", "cluster", "generic"}
GROUP_COLOURS = {"account": "#1F2A44", "region": "#6B7280", "network": "#0FA3B1", "subnet": "#3BA55C",
                 "trust": "#D64545", "cluster": "#7C3AED", "generic": "#6B7280"}


class ModelError(ValueError):
    pass


def load_model(path: str) -> dict:
    p = Path(path)
    raw = p.read_text(encoding="utf-8")
    if p.suffix.lower() in (".yaml", ".yml"):
        try:
            import yaml
        except ImportError:
            sys.exit("PyYAML is required for YAML models: pip install pyyaml (or use JSON)")
        return yaml.safe_load(raw)
    return json.loads(raw)


def validate_model(m: dict) -> list[str]:
    """Return a list of warnings; raise ModelError on errors that would misrepresent the design."""
    errors, warnings = [], []
    ident = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
    groups = {g["id"]: g for g in m.get("groups", [])}
    nodes = {n["id"]: n for n in m.get("nodes", [])}
    if not nodes:
        errors.append("model has no nodes")
    for coll, name in ((groups, "group"), (nodes, "node")):
        for i in coll:
            if not ident.match(str(i)):
                errors.append(f"{name} id '{i}' must match [A-Za-z_][A-Za-z0-9_]*")
    dup = set(groups) & set(nodes)
    if dup:
        errors.append(f"ids used for both groups and nodes: {sorted(dup)}")
    for g in groups.values():
        if g.get("parent") and g["parent"] not in groups:
            errors.append(f"group '{g['id']}' has unknown parent '{g['parent']}'")
        if g.get("kind", "generic") not in GROUP_KINDS:
            warnings.append(f"group '{g['id']}' kind '{g.get('kind')}' not in {sorted(GROUP_KINDS)}")
    for gid in groups:  # cycle check
        seen, cur = set(), gid
        while cur:
            if cur in seen:
                errors.append(f"group parent cycle involving '{gid}'")
                break
            seen.add(cur)
            cur = groups.get(cur, {}).get("parent")
    for n in nodes.values():
        if n.get("group") and n["group"] not in groups:
            errors.append(f"node '{n['id']}' has unknown group '{n['group']}'")
        if n.get("kind", "service") not in NODE_KINDS:
            warnings.append(f"node '{n['id']}' kind '{n.get('kind')}' not in {sorted(NODE_KINDS)}")
    for i, e in enumerate(m.get("edges", [])):
        for end in ("from", "to"):
            if e.get(end) not in nodes:
                errors.append(f"edge {i} {end} '{e.get(end)}' is not a node")
        if not e.get("label"):
            warnings.append(f"edge {e.get('from')}->{e.get('to')} has no label (say what flows and how)")
    if not groups:
        warnings.append("no groups: diagrams should show account/network/trust boundaries")
    connected = {e.get("from") for e in m.get("edges", [])} | {e.get("to") for e in m.get("edges", [])}
    for n in nodes:
        if n not in connected:
            warnings.append(f"node '{n}' has no relationships")
    if errors:
        raise ModelError("; ".join(errors))
    return warnings


def children(m):
    groups = m.get("groups", [])
    kids = {None: {"groups": [], "nodes": []}}
    for g in groups:
        kids.setdefault(g["id"], {"groups": [], "nodes": []})
    for g in groups:
        kids[g.get("parent")]["groups"].append(g)
    for n in m.get("nodes", []):
        kids[n.get("group")]["nodes"].append(n)
    return kids


def node_text(n, sep):
    return n.get("label", n["id"]) + (f"{sep}{n['tech']}" if n.get("tech") else "")


# ------------------------------------------------------------------------------- Mermaid
def to_mermaid(m: dict) -> str:
    kids = children(m)
    lines = [f"---\ntitle: {m.get('title', 'Architecture')}\n---", f"flowchart {m.get('direction', 'LR')}"]

    def q(t):
        return '"' + str(t).replace('"', "#quot;") + '"'

    shapes = {"database": ("[(", ")]"), "person": ("([", "])"), "queue": ("[[", "]]"), "external": ("[/", "/]"),
              "storage": ("[(", ")]"), "firewall": ("{{", "}}"), "service": ("[", "]")}

    def emit(gid, indent):
        pad = "  " * indent
        for n in kids[gid]["nodes"]:
            o, c = shapes.get(n.get("kind", "service"), ("[", "]"))
            lines.append(f"{pad}{n['id']}{o}{q(node_text(n, '<br/>'))}{c}")
        for g in kids[gid]["groups"]:
            lines.append(f"{pad}subgraph {g['id']}[{q(g.get('label', g['id']))}]")
            emit(g["id"], indent + 1)
            lines.append(f"{pad}end")

    emit(None, 1)
    arrows = {"sync": "-->", "async": "-.->", "data": "==>"}
    for e in m.get("edges", []):
        a = arrows.get(e.get("style", "sync"), "-->")
        lbl = e.get("label", "") + (f" ({e['tech']})" if e.get("tech") else "")
        lines.append(f"  {e['from']} {a}|{q(lbl)}| {e['to']}" if lbl else f"  {e['from']} {a} {e['to']}")
    lines.append("  classDef external fill:#F3F5F8,stroke:#6B7280,stroke-dasharray:4 3")
    lines.append("  classDef database fill:#E8F4F8,stroke:#1F2A44")
    lines.append("  classDef firewall fill:#FDECEC,stroke:#D64545")
    for kind in ("external", "database", "firewall"):
        ids = [n["id"] for n in m.get("nodes", []) if n.get("kind") == kind]
        if ids:
            lines.append(f"  class {','.join(ids)} {kind}")
    for g in m.get("groups", []):
        col = GROUP_COLOURS.get(g.get("kind", "generic"), "#6B7280")
        lines.append(f"  style {g['id']} fill:none,stroke:{col},stroke-dasharray:6 4")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------------------- PlantUML
def to_plantuml(m: dict) -> str:
    kids = children(m)
    lines = ["@startuml", f"title {m.get('title', 'Architecture')}",
             "left to right direction" if m.get("direction", "LR") == "LR" else "top to bottom direction",
             "skinparam shadowing false", "skinparam rectangle<<boundary>> {", "  BorderStyle dashed", "  BackgroundColor transparent", "}"]
    kw = {"database": "database", "person": "actor", "queue": "queue", "storage": "storage",
          "external": "rectangle", "firewall": "rectangle", "service": "rectangle"}

    def esc(t):
        return str(t).replace('"', "'")

    def emit(gid, indent):
        pad = "  " * indent
        for n in kids[gid]["nodes"]:
            k = n.get("kind", "service")
            stereo = " <<external>>" if k == "external" else (" <<firewall>>" if k == "firewall" else "")
            lines.append(f'{pad}{kw.get(k, "rectangle")} "{esc(node_text(n, chr(92) + "n"))}" as {n["id"]}{stereo}')
        for g in kids[gid]["groups"]:
            lines.append(f'{pad}rectangle "{esc(g.get("label", g["id"]))}" as {g["id"]} <<boundary>> {{')
            emit(g["id"], indent + 1)
            lines.append(f"{pad}}}")

    emit(None, 0)
    arrows = {"sync": "-->", "async": "..>", "data": "==>"}
    for e in m.get("edges", []):
        lbl = esc(e.get("label", "") + (f" ({e['tech']})" if e.get("tech") else ""))
        lines.append(f"{e['from']} {arrows.get(e.get('style', 'sync'), '-->')} {e['to']}" + (f" : {lbl}" if lbl else ""))
    lines.append("@enduml")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------------------- Structurizr DSL
def to_structurizr(m: dict) -> str:
    groups = {g["id"]: g for g in m.get("groups", [])}

    def path(gid):
        parts = []
        while gid:
            parts.append(groups[gid].get("label", gid).replace("/", "-").replace('"', "'"))
            gid = groups[gid].get("parent")
        return "/".join(reversed(parts))

    def esc(t):
        return str(t).replace('"', "'")

    title = esc(m.get("title", "Architecture"))
    inside = [n for n in m.get("nodes", []) if n.get("kind") not in ("person", "external")]
    outside = [n for n in m.get("nodes", []) if n.get("kind") in ("person", "external")]
    out = [f'workspace "{title}" "Generated by generate_architecture_diagrams.py" {{', "  !identifiers hierarchical",
           "  model {", '    properties {', '      "structurizr.groupSeparator" "/"', "    }"]
    for n in outside:
        kw = "person" if n.get("kind") == "person" else "softwareSystem"
        tag = ' "External"' if n.get("kind") == "external" else ""
        line = f'    {n["id"]} = {kw} "{esc(n.get("label", n["id"]))}" "{esc(n.get("description", n.get("tech", "")))}"'
        out.append(line + (tag if kw == "softwareSystem" else ""))
    out.append(f'    system = softwareSystem "{title}" {{')
    by_group: dict = {}
    for n in inside:
        by_group.setdefault(n.get("group"), []).append(n)
    for gid, members in by_group.items():
        pad = "      "
        if gid:
            out.append(f'      group "{path(gid)}" {{')
            pad = "        "
        for n in members:
            tags = {"database": "Database", "queue": "Queue", "storage": "Database", "firewall": "Firewall"}.get(n.get("kind"), "")
            out.append(f'{pad}{n["id"]} = container "{esc(n.get("label", n["id"]))}" "{esc(n.get("description", ""))}" '
                       f'"{esc(n.get("tech", ""))}"' + (f' "{tags}"' if tags else ""))
        if gid:
            out.append("      }")
    out.append("    }")
    ref = {n["id"]: (n["id"] if n in outside else f"system.{n['id']}") for n in m.get("nodes", [])}
    for e in m.get("edges", []):
        out.append(f'    {ref[e["from"]]} -> {ref[e["to"]]} "{esc(e.get("label", ""))}" "{esc(e.get("tech", ""))}"')
    out += ["  }", "  views {", "    systemContext system {", "      include *", "      autolayout lr", "    }",
            "    container system {", "      include *", "      autolayout lr", "    }", "    styles {",
            '      element "Database" {', "        shape cylinder", "      }",
            '      element "Queue" {', "        shape pipe", "      }",
            '      element "External" {', "        background #999999", "      }",
            '      element "Person" {', "        shape person", "      }", "    }", "  }", "}"]
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------- draw.io
NODE_W, NODE_H, PAD, HEADER, GAP = 170, 64, 20, 30, 30


def _ranks(m):
    nodes = [n["id"] for n in m.get("nodes", [])]
    rank = {n: 0 for n in nodes}
    for _ in range(len(nodes)):
        changed = False
        for e in m.get("edges", []):
            if e["from"] != e["to"] and rank[e["to"]] < rank[e["from"]] + 1 and rank[e["from"]] < len(nodes):
                rank[e["to"]] = rank[e["from"]] + 1
                changed = True
        if not changed:
            break
    return rank


def to_drawio(m: dict) -> str:
    kids = children(m)
    rank = _ranks(m)
    horizontal = m.get("direction", "LR") == "LR"
    cells = []
    geo = {}

    def item_rank(kind, obj):
        if kind == "node":
            return rank.get(obj["id"], 0)
        ks = kids[obj["id"]]
        vals = [item_rank("node", n) for n in ks["nodes"]] + [item_rank("group", g) for g in ks["groups"]]
        return min(vals) if vals else 0

    def layout(gid):
        """Return (w, h) of container gid and record child geometry relative to it."""
        items = [("group", g) for g in kids[gid]["groups"]] + [("node", n) for n in kids[gid]["nodes"]]
        items.sort(key=lambda it: item_rank(*it))
        sizes = []
        for kind, obj in items:
            sizes.append(layout(obj["id"]) if kind == "group" else (NODE_W, NODE_H))
        top = HEADER if gid else 0
        n = len(items)
        cols = n if gid is None else max(1, math.ceil(math.sqrt(n)))
        if not horizontal and gid is None:
            cols = 1
        x, y, row_h, maxw, col = PAD, top + PAD, 0, 0, 0
        for (kind, obj), (w, h) in zip(items, sizes):
            if col == cols:
                x, y, col = PAD, y + row_h + GAP, 0
                row_h = 0
            geo[obj["id"]] = (x, y, w, h)
            x += w + GAP
            row_h = max(row_h, h)
            maxw = max(maxw, x)
            col += 1
        return (max(maxw - GAP + PAD, NODE_W + 2 * PAD), y + row_h + PAD) if items else (NODE_W + 2 * PAD, top + 2 * PAD)

    layout(None)
    node_styles = {
        "service": "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#0FA3B1;strokeWidth=2;",
        "database": "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=10;fillColor=#E8F4F8;strokeColor=#1F2A44;",
        "storage": "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;size=10;fillColor=#E8F4F8;strokeColor=#1F2A44;",
        "queue": "shape=process;whiteSpace=wrap;html=1;fillColor=#EEF2FF;strokeColor=#1F2A44;",
        "person": "ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#1F2A44;",
        "external": "rounded=1;whiteSpace=wrap;html=1;dashed=1;fillColor=#F3F5F8;strokeColor=#6B7280;",
        "firewall": "rounded=0;whiteSpace=wrap;html=1;fillColor=#FDECEC;strokeColor=#D64545;strokeWidth=2;",
    }
    cells.append('<mxCell id="0" />')
    cells.append('<mxCell id="1" parent="0" />')

    def emit(gid):
        parent = gid or "1"
        for g in kids[gid]["groups"]:
            x, y, w, h = geo[g["id"]]
            col = GROUP_COLOURS.get(g.get("kind", "generic"), "#6B7280")
            style = (f"rounded=0;whiteSpace=wrap;html=1;dashed=1;fillColor=none;strokeColor={col};"
                     f"verticalAlign=top;align=left;spacingLeft=8;fontStyle=1;fontColor={col};container=1;collapsible=0;")
            cells.append(f'<mxCell id={quoteattr(g["id"])} value={quoteattr(g.get("label", g["id"]))} '
                         f'style={quoteattr(style)} vertex="1" parent={quoteattr(parent)}>'
                         f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')
            emit(g["id"])
        for n in kids[gid]["nodes"]:
            x, y, w, h = geo[n["id"]]
            label = escape(n.get("label", n["id"])) + (f"<br><font color='#6B7280'>{escape(n['tech'])}</font>" if n.get("tech") else "")
            style = node_styles.get(n.get("kind", "service"), node_styles["service"])
            cells.append(f'<mxCell id={quoteattr(n["id"])} value={quoteattr(label)} style={quoteattr(style)} '
                         f'vertex="1" parent={quoteattr(parent)}>'
                         f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')

    emit(None)
    for i, e in enumerate(m.get("edges", [])):
        dashed = "dashed=1;" if e.get("style") == "async" else ""
        width = "strokeWidth=3;" if e.get("style") == "data" else "strokeWidth=1.5;"
        style = f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor=#1F2A44;{dashed}{width}"
        lbl = e.get("label", "") + (f" ({e['tech']})" if e.get("tech") else "")
        cells.append(f'<mxCell id="e{i}" value={quoteattr(lbl)} style={quoteattr(style)} edge="1" parent="1" '
                     f'source={quoteattr(e["from"])} target={quoteattr(e["to"])}>'
                     f'<mxGeometry relative="1" as="geometry" /></mxCell>')
    body = "\n        ".join(cells)
    title = quoteattr(m.get("title", "Architecture"))
    return (f'<mxfile host="generate_architecture_diagrams.py">\n  <diagram name={title} id="arch">\n'
            f'    <mxGraphModel grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" page="1">\n'
            f'      <root>\n        {body}\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')


WRITERS = {"mermaid": (".mmd", to_mermaid), "plantuml": (".puml", to_plantuml),
           "structurizr": (".dsl", to_structurizr), "drawio": (".drawio", to_drawio)}

EXAMPLE = """title: Orders platform - AWS production
direction: LR
groups:
  - {id: internet, label: "Internet (untrusted)", kind: trust}
  - {id: aws, label: "AWS account: prod-orders (eu-west-1)", kind: account}
  - {id: vpc, label: "VPC 10.64.0.0/20", parent: aws, kind: network}
  - {id: pub, label: "Public subnets (3 AZ)", parent: vpc, kind: subnet}
  - {id: app, label: "Private app subnets (3 AZ)", parent: vpc, kind: subnet}
  - {id: data, label: "Private data subnets (3 AZ)", parent: vpc, kind: subnet}
nodes:
  - {id: user, label: "Customer", kind: person, group: internet}
  - {id: cdn, label: "CloudFront + AWS WAF", tech: "Edge", group: aws}
  - {id: alb, label: "Application Load Balancer", tech: "ELB", group: pub}
  - {id: api, label: "Orders API", tech: "ECS Fargate", group: app}
  - {id: worker, label: "Fulfilment worker", tech: "ECS Fargate", group: app}
  - {id: queue, label: "Order events", tech: "SQS", kind: queue, group: aws}
  - {id: db, label: "Orders DB", tech: "Aurora PostgreSQL Multi-AZ", kind: database, group: data}
  - {id: pay, label: "Payment provider", kind: external}
edges:
  - {from: user, to: cdn, label: "HTTPS 443"}
  - {from: cdn, to: alb, label: "HTTPS 443"}
  - {from: alb, to: api, label: "HTTP 8080"}
  - {from: api, to: db, label: "SQL over TLS 5432"}
  - {from: api, to: queue, label: "Publish OrderCreated", style: async}
  - {from: queue, to: worker, label: "Poll messages", style: async}
  - {from: worker, to: db, label: "Update status"}
  - {from: api, to: pay, label: "Authorize payment (HTTPS)"}
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model", nargs="?")
    ap.add_argument("--out", default="diagrams")
    ap.add_argument("--formats", default="mermaid,plantuml,structurizr,drawio")
    ap.add_argument("--example", action="store_true", help="print a sample YAML model")
    a = ap.parse_args(argv)
    if a.example:
        print(EXAMPLE)
        return 0
    if not a.model:
        ap.error("model is required (or use --example)")
    m = load_model(a.model)
    try:
        warnings = validate_model(m)
    except ModelError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = Path(a.model).stem
    for fmt in [f.strip() for f in a.formats.split(",") if f.strip()]:
        if fmt not in WRITERS:
            print(f"ERROR: unknown format '{fmt}'. Choose from {', '.join(WRITERS)}", file=sys.stderr)
            return 2
        ext, fn = WRITERS[fmt]
        path = out / f"{stem}{ext}"
        path.write_text(fn(m), encoding="utf-8")
        print(f"wrote {path}")
    for w in warnings:
        print(f"WARNING: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
