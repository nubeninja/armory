#!/usr/bin/env python3
"""Build the eval-report site that CI publishes to GitHub Pages.

Input: a directory with one sub-directory per plugin, named ``eval-<plugin>`` (the
artifacts that plugin-ci.yml uploads). Each holds ``report.html`` (the full report)
and ``eval.log`` (the text summary printed by ``claude plugin eval``).
Output: ``<out>/index.html`` (one summary table, a row per skill) and
``<out>/<plugin>/`` with the report and the log.

    python3 scripts/build_eval_site.py eval-reports site
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

ANSI = re.compile(r"\x1b\[[0-9;]*m")
CASE = re.compile(
    r"^\s*(?P<mark>[✓✗])\s+(?P<name>\S+)\s+with\s+(?P<with>[\d.]+)\s+without\s+(?P<without>[\d.]+)"
    r"\s+Δ\s+(?P<delta>\S+)\s+\((?P<runs>\d+) runs?\)\s+\$(?P<cost>[\d.]+)"
)
SINGLE = re.compile(
    r"^\s*(?P<mark>[✓✗])\s+(?P<name>\S+)\s+score\s+(?P<score>[\d.]+)\s+\((?P<runs>\d+) runs?\)\s+\$(?P<cost>[\d.]+)"
)
TOTAL = re.compile(r"(?P<n>\d+) case\(s\)\s+·\s+mean Δ\s+(?P<delta>\S+)")


def parse_log(text: str) -> dict:
    """Case rows and the overall line from an eval log."""
    cases, total = [], None
    for line in ANSI.sub("", text).splitlines():
        m = CASE.match(line)
        if m:
            cases.append(
                {
                    "name": m["name"],
                    "ok": m["mark"] == "✓",
                    "with": float(m["with"]),
                    "without": float(m["without"]),
                    "delta": m["delta"],
                    "cost": float(m["cost"]),
                }
            )
            continue
        m = SINGLE.match(line)
        if m:
            cases.append(
                {"name": m["name"], "ok": m["mark"] == "✓", "with": float(m["score"]),
                 "without": None, "delta": "n/a", "cost": float(m["cost"])}
            )
            continue
        t = TOTAL.search(line)
        if t:
            total = {"cases": int(t["n"]), "delta": t["delta"]}
    return {"cases": cases, "total": total}


def _load_info(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def summarise(plugin: str, directory: Path) -> dict:
    log = directory / "eval.log"
    parsed = parse_log(log.read_text(errors="replace")) if log.exists() else {"cases": [], "total": None}
    cases = parsed["cases"]
    return {
        "plugin": plugin,
        "cases": cases,
        "passed": sum(c["ok"] for c in cases),
        "worse": sum(c["without"] is not None and c["with"] < c["without"] for c in cases),
        "same": sum(c["without"] is not None and c["with"] == c["without"] for c in cases),
        "better": sum(c["without"] is not None and c["with"] > c["without"] for c in cases),
        "cost": sum(c["cost"] for c in cases),
        "has_report": (directory / "report.html").exists(),
        "has_log": log.exists(),
        "info": _load_info(directory / "run-info.json"),
    }


def _label(info: dict) -> str:
    if not info:
        return "not recorded"
    base = "with baseline" if info.get("baseline") else "no baseline"
    return f'{info.get("model", "?")} · {info.get("effort", "?")} · {base}'


def render_index(rows: list[dict], meta: dict) -> str:
    e = html.escape
    body = []
    for r in rows:
        n = len(r["cases"])
        status = "no scored cases" if n == 0 else ("pass" if r["passed"] == n else "FAIL")
        cls = {"pass": "ok", "FAIL": "bad"}.get(status, "na")
        links = []
        if r["has_report"]:
            links.append(f'<a href="{e(r["plugin"])}/report.html">full report</a>')
        if r["has_log"]:
            links.append(f'<a href="{e(r["plugin"])}/eval.log">log</a>')
        label = _label(r["info"])
        body.append(
            f'<tr><td><b>{e(r["plugin"])}</b></td><td class="{cls}">{status}</td>'
            f"<td>{r['passed']}/{n}</td><td>{r['better']}</td><td>{r['same']}</td><td>{r['worse']}</td>"
            f"<td>${r['cost']:.2f}</td><td>{' · '.join(links)}</td><td>{e(label)}</td></tr>"
        )
        for c in r["cases"]:
            wo = "n/a" if c["without"] is None else format(c["without"], ".2f")
            body.append(
                f'<tr class="case"><td>&nbsp;&nbsp;{e(c["name"])}</td>'
                f'<td class="{"ok" if c["ok"] else "bad"}">{"pass" if c["ok"] else "FAIL"}</td>'
                f'<td colspan="2">with {c["with"]:.2f}</td><td colspan="2">without {wo}</td>'
                f'<td>${c["cost"]:.2f}</td><td>Δ {e(c["delta"])}</td></tr>'
            )
    run = meta.get("run_url", "")
    run_link = f' · <a href="{e(run)}">workflow run</a>' if run else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Clan eval reports</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{{font:15px/1.5 system-ui,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#1b1f24}}
table{{border-collapse:collapse;width:100%}}th,td{{padding:.35rem .6rem;border-bottom:1px solid #d8dee4;text-align:left}}
tr.case td{{color:#57606a;font-size:13px}}.ok{{color:#1a7f37;font-weight:600}}.bad{{color:#cf222e;font-weight:600}}.na{{color:#6e7781}}
</style></head><body>
<h1>Clan eval reports</h1>
<p>Commit <code>{e(meta.get("sha", "")[:7])}</code> on <code>{e(meta.get("ref", ""))}</code>{run_link}.
Each case runs with and without the plugin (unless a run says "no baseline"); the model and effort used are shown per skill, so only compare runs that match; a case passes at the gate score (0.80). "better / same / worse" compare the with-plugin score to the baseline.</p>
<table><thead><tr><th>Skill</th><th>Gate</th><th>Cases passed</th><th>Better</th><th>Same</th><th>Worse</th><th>Cost</th><th>Links</th><th>Model · effort</th></tr></thead>
<tbody>{"".join(body)}</tbody></table>
<p class="na">Plugins with no eval suite (the role bundles) are not listed.</p>
</body></html>
"""


def _plugin_dirs(src: Path) -> list:
    """(plugin, directory) pairs. download-artifact puts each artifact in its own
    ``eval-<plugin>`` folder, except when only one artifact matches: then its files
    land directly in ``src`` and the plugin name comes from run-info.json."""
    pairs = []
    for d in sorted(p for p in src.iterdir() if p.is_dir() and p.name.startswith("eval-")):
        pairs.append((d.name[len("eval-"):], d))
    if not pairs and ((src / "eval.log").exists() or (src / "report.html").exists()):
        info = _load_info(src / "run-info.json")
        pairs.append((info.get("plugin", "plugin"), src))
    return pairs


def build(src: Path, out: Path, meta: dict) -> list[dict]:
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for plugin, d in _plugin_dirs(src):
        row = summarise(plugin, d)
        rows.append(row)
        dest = out / plugin
        dest.mkdir(parents=True, exist_ok=True)
        for name in ("report.html", "eval.log"):
            if (d / name).exists():
                shutil.copy2(d / name, dest / name)
    (out / "index.html").write_text(render_index(rows, meta), encoding="utf-8")
    (out / ".nojekyll").write_text("")
    return rows


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    meta = {
        "sha": os.environ.get("GITHUB_SHA", ""),
        "ref": os.environ.get("GITHUB_REF_NAME", ""),
        "run_url": (
            f'{os.environ.get("GITHUB_SERVER_URL", "")}/{os.environ.get("GITHUB_REPOSITORY", "")}'
            f'/actions/runs/{os.environ.get("GITHUB_RUN_ID", "")}'
            if os.environ.get("GITHUB_RUN_ID")
            else ""
        ),
    }
    rows = build(Path(argv[1]), Path(argv[2]), meta)
    print(f"site built for {len(rows)} plugin(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
