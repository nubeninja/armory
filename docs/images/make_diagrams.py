#!/usr/bin/env python3
"""Generate README diagrams in light and dark variants.

- docs/images/how-it-fits-{light,dark}.svg  (root README)
- plugins/<skill>/docs/images/flow-{light,dark}.svg  (DevOps plugin READMEs)

Shares the palette and motion style of make_hero.py. Run:
python3 docs/images/make_diagrams.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from make_hero import MONO, SANS, THEMES  # noqa: E402

STYLE = """
.flow{stroke-dasharray:10 8;animation:flow 1.2s linear infinite}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.4s ease-in-out infinite}
.up{animation:up .6s cubic-bezier(.2,.7,.2,1) both}
@keyframes flow{to{stroke-dashoffset:-18}}
@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.05)}}
@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion: reduce){*{animation:none!important}}
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def head(w, h, label, c):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{esc(label)}"><title>{esc(label)}</title><style>{STYLE}</style>'
            f'<rect width="{w}" height="{h}" fill="{c["bg"]}"/><g font-family="{SANS}">')


def arrow(o, x1, y, x2, color):
    o.append(f'<path class="flow" d="M{x1} {y} H{x2 - 4}" fill="none" stroke="{color}" stroke-width="3"/>')
    o.append(f'<path d="M{x2 - 12} {y - 8} L{x2} {y} L{x2 - 12} {y + 8}" fill="none" stroke="{color}" stroke-width="3"/>')


# ---------------------------------------------------------------- skill flows

def flow(c, title, steps, chips, verdict=None):
    W, H = 1400, 420
    o = [head(W, H, title + ": " + "; ".join(s[0] for s in steps), c)]
    o.append(f'<text x="40" y="58" font-size="30" fill="{c["fg"]}" font-weight="800">{esc(title)}</text>')
    n = len(steps)
    gap = 44
    bw = (W - 80 - gap * (n - 1)) / n
    y, bh = 96, 200
    for i, (name, key, lines) in enumerate(steps):
        x = 40 + i * (bw + gap)
        last = verdict is not None and i == n - 1
        o.append('<g>')
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="14" fill="{c["card"]}" '
                 f'stroke="{c[key] if last else c["line"]}" stroke-width="2"/>')
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="8" rx="4" fill="{c[key]}"/>')
        o.append(f'<circle cx="{x + 30:.1f}" cy="{y + 44}" r="15" fill="{c[key + "_bg"] if key + "_bg" in c else c["track"]}" stroke="{c[key]}" stroke-width="2"/>')
        o.append(f'<text x="{x + 30:.1f}" y="{y + 50}" font-size="16" fill="{c[key]}" font-weight="800" text-anchor="middle">{i + 1}</text>')
        o.append(f'<text x="{x + 54:.1f}" y="{y + 52}" font-size="22" fill="{c["fg"]}" font-weight="700">{esc(name)}</text>')
        if last:
            for j, (label, vk) in enumerate(verdict):
                vy = y + 74 + j * 40
                cls = ' class="pulse"' if j == 0 else ""
                o.append(f'<g{cls}><rect x="{x + 18:.1f}" y="{vy}" width="{bw - 36:.1f}" height="30" rx="15" '
                         f'fill="{c[vk + "_bg"]}" stroke="{c[vk]}" stroke-width="1.5"/>')
                o.append(f'<text x="{x + bw / 2:.1f}" y="{vy + 21}" font-size="15" fill="{c[vk]}" font-weight="800" '
                         f'text-anchor="middle">{esc(label)}</text></g>')
        else:
            for j, line in enumerate(lines):
                assert len(line) <= 24, line
                o.append(f'<text x="{x + 20:.1f}" y="{y + 100 + j * 30}" font-size="16" fill="{c["muted"]}">{esc(line)}</text>')
        o.append('</g>')
        if i < n - 1:
            arrow(o, x + bw + 4, y + bh / 2, x + bw + gap - 4, c["amber"])
    # guardrail chips
    cy = 340
    o.append(f'<text x="40" y="{cy + 26}" font-size="18" fill="{c["muted"]}" font-weight="600">Always</text>')
    x = 116
    for chip in chips:
        w = 30 + len(chip) * 8.6
        o.append(f'<rect x="{x:.1f}" y="{cy}" width="{w:.1f}" height="38" rx="8" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>')
        o.append(f'<text x="{x + 15:.1f}" y="{cy + 25}" font-size="16" fill="{c["fg"]}">{esc(chip)}</text>')
        x += w + 10
    assert x < W, title
    o.append('</g></svg>')
    return "".join(o)


FLOWS = {
    "cicd-pipeline": dict(
        title="How cicd-pipeline shapes a pipeline",
        steps=[
            ("Verify", "blue", ["every PR and push", "lint, type check, tests", "IaC and workflow lint"]),
            ("Security", "rose", ["every PR", "secrets, deps, SAST, IaC", "fail on high, critical"]),
            ("Build once", "accent", ["main and tags", "one immutable artifact", "SBOM, provenance, sign"]),
            ("Promote", "violet", ["same digest everywhere", "dev, then staging", "no rebuild per env"]),
            ("Production", "amber", ["gated environment", "required reviewers", "never auto-cancelled"]),
        ],
        chips=["least-privilege tokens", "actions pinned to SHAs", "OIDC, no stored keys",
               "timeouts on every job"],
    ),
    "terraform-review": dict(
        title="How terraform-review reaches a verdict",
        steps=[
            ("Scope", "blue", ["module, root or PR diff", "tool and versions", "backend and env"]),
            ("Toolchain", "violet", ["read-only checks", "fmt, validate, tflint", "trivy or checkov"]),
            ("Plan", "amber", ["create, update counts", "every replace, delete", "stateful flagged"]),
            ("Checklist", "rose", ["blast radius, destroys", "IAM, network, secrets", "state and pinning"]),
            ("Verdict", "accent", []),
        ],
        verdict=[("Safe to apply", "accent"), ("Apply after fixes", "amber"), ("Do not apply", "rose")],
        chips=["never apply or destroy", "plan only on request", "file or address per finding"],
    ),
    "gitops": dict(
        title="How gitops designs, reviews and debugs delivery",
        steps=[
            ("Git repo", "blue", ["apps/<app>/base", "overlays/<env>", "clusters/, infra/"]),
            ("Promotion PR", "violet", ["envs are folders", "bump the image digest", "reviewed for prod"]),
            ("Controller", "accent", ["Argo CD or Flux", "sync waves, dependsOn", "prune and self-heal"]),
            ("Cluster", "amber", ["AppProjects, tenants", "external secrets", "health checks"]),
            ("Debug path", "rose", ["status and diff", "source, build, resource", "controller logs"]),
        ],
        chips=["no plain secrets in Git", "images by digest", "one app per Application",
               "asks before any sync"],
    ),
    "container-hardening": dict(
        title="How container-hardening secures a workload",
        steps=[
            ("Dockerfile", "blue", ["multi-stage build", "pinned minimal base", "non-root, no secrets"]),
            ("Image scan", "rose", ["trivy or grype", "fixed vs unfixed CVEs", "regular rebuilds"]),
            ("Supply chain", "violet", ["SBOM with syft", "cosign sign by digest", "attest provenance"]),
            ("Pod spec", "amber", ["restricted profile", "read-only root fs", "drop ALL capabilities"]),
            ("Report", "accent", ["Critical to Low table", "hardened files or diffs", "how to verify"]),
        ],
        chips=["image by digest", "no privileged or host access", "rescan before claiming a fix"],
    ),
    "threat-model": dict(
        title="How threat-model builds a threat model",
        steps=[
            ("Scope", "blue", ["read the repo first", "routes, IaC, identity", "assumptions stated"]),
            ("Model", "violet", ["elements and flows", "trust boundaries", "Mermaid data flow"]),
            ("Threats", "rose", ["STRIDE per element", "LINDDUN for personal", "admin, CI, LLM paths"]),
            ("Rate", "amber", ["likelihood x impact", "High, Medium, Low", "or your own method"]),
            ("Register", "accent", ["controls with evidence", "mitigation and status", "top risks, questions"]),
        ],
        chips=["design level, no exploits", "evidence or assumption", "revisit on big changes"],
    ),
    "appsec-review": dict(
        title="How appsec-review reviews code",
        steps=[
            ("Scope", "blue", ["diff and its callers", "framework defences", "attack surface"]),
            ("Tools", "violet", ["semgrep, gitleaks", "osv-scanner", "leads, not findings"]),
            ("Trace", "amber", ["untrusted sources", "to dangerous sinks", "per entry point"]),
            ("Checklist", "rose", ["OWASP Top 10:2025", "API Top 10, ASVS 5.0", "access, auth, crypto"]),
            ("Verdict", "accent", []),
        ],
        verdict=[("Block merge", "rose"), ("Merge after fixes", "amber"), ("No issues in scope", "accent")],
        chips=["file and line per finding", "fixes in project style", "no exploit payloads"],
    ),
    "compliance-gap": dict(
        title="How compliance-gap finds the gaps",
        steps=[
            ("Frame", "blue", ["SOC 2 or ISO 27001", "Type 1, Type 2, scope", "system boundary"]),
            ("Evidence", "violet", ["IaC, CI, settings", "policy documents", "read-only only"]),
            ("Assess", "amber", ["every in-scope control", "crosswalk shares proof", "Met, Partial, Gap"]),
            ("Register", "rose", ["control and evidence", "gap and remediation", "P1, P2, P3"]),
            ("Plan", "green", ["P1 fixes first", "change in your stack", "evidence to prepare"]),
        ],
        chips=["never claims compliance", "exact control IDs", "versions checked at source"],
    ),
    "audit-evidence": dict(
        title="How audit-evidence collects proof",
        steps=[
            ("Request", "blue", ["controls and period", "systems in scope", "read-only access"]),
            ("Collect", "violet", ["full population first", "command and timestamp", "per control folder"]),
            ("Protect", "amber", ["redact secrets, PII", "SHA-256 every file", "never edit after"]),
            ("Sample", "rose", ["sizes by frequency", "recorded seed", "no swapping failures"]),
            ("Index", "green", ["INDEX.md, MISSING.md", "exceptions reported", "re-collect at end"]),
        ],
        chips=["never fabricated or backdated", "no settings changed", "gaps recorded honestly"],
    ),
}

# ---------------------------------------------------------------- how it fits

BUNDLES = [
    ("architect-pack", "accent", [("archwyn", "/archwyn:design · review · deck"),
                                  ("archsmith", "/archsmith:diagram · refresh · slides")]),
    ("devops-pack", "blue", [("cicd-pipeline", "/cicd-pipeline:cicd-pipeline"),
                             ("terraform-review", "/terraform-review:terraform-review"),
                             ("gitops", "/gitops:gitops"),
                             ("container-hardening", "/container-hardening:container-hardening")]),
    ("security-pack", "rose", [("threat-model", "/threat-model:threat-model"),
                               ("appsec-review", "/appsec-review:appsec-review")]),
    ("compliance-pack", "green", [("compliance-gap", "/compliance-gap:compliance-gap"),
                                  ("audit-evidence", "/audit-evidence:audit-evidence")]),
]
PLANNED = [("sre-pack", "amber"), ("qa-pack", "violet")]


def fits(c):
    W = 1400
    rows = sum(len(m) for _, _, m in BUNDLES)
    H = 196 + rows * 54 - len(BUNDLES) * 10 + len(BUNDLES) * 30 + 150
    label = ("How the clan fits together: the marketplace offers role bundles, each bundle installs "
             "skill plugins, and each plugin adds slash commands. all-pack installs everything.")
    o = [head(W, H, label, c)]
    o.append(f'<text x="40" y="58" font-size="30" fill="{c["fg"]}" font-weight="800">How the clan fits together</text>')
    cols = [(40, "Marketplace"), (330, "Bundles"), (680, "Skill plugins"), (990, "Slash commands")]
    for x, t in cols:
        o.append(f'<text x="{x}" y="104" font-size="16" fill="{c["muted"]}" font-weight="700" letter-spacing="1.5">{t.upper()}</text>')

    # marketplace node
    o.append(f'<rect x="40" y="250" width="220" height="110" rx="16" fill="{c["accent_bg"]}" stroke="{c["accent"]}" stroke-width="3"/>')
    o.append(f'<text x="150" y="300" font-size="30" fill="{c["fg"]}" font-weight="800" text-anchor="middle">cl<tspan fill="{c["accent"]}">an</tspan></text>')
    o.append(f'<text x="150" y="332" font-size="15" fill="{c["muted"]}" text-anchor="middle" font-family="{MONO}">marketplace.json</text>')

    # all-pack
    o.append(f'<rect x="330" y="124" width="290" height="48" rx="12" fill="{c["card"]}" stroke="{c["accent"]}" stroke-width="2" stroke-dasharray="6 5"/>')
    o.append(f'<text x="350" y="155" font-size="19" fill="{c["fg"]}" font-weight="700" font-family="{MONO}">all-pack</text>')
    o.append(f'<text x="604" y="154" font-size="14" fill="{c["muted"]}" text-anchor="end">every skill plugin</text>')
    o.append(f'<path class="flow" d="M260 305 H295 M295 148 H326" fill="none" stroke="{c["amber"]}" stroke-width="3"/>')
    mids = [148]

    y = 196
    row_h, row_gap = 44, 10
    for b, (name, key, members) in enumerate(BUNDLES):
        top = y
        bh = len(members) * row_h + (len(members) - 1) * row_gap
        mid = top + bh / 2
        o.append('<g>')
        o.append(f'<rect x="330" y="{top}" width="290" height="{bh}" rx="12" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>')
        o.append(f'<rect x="330" y="{top}" width="8" height="{bh}" rx="4" fill="{c[key]}"/>')
        o.append(f'<text x="354" y="{mid + 7:.0f}" font-size="20" fill="{c["fg"]}" font-weight="700" font-family="{MONO}">{name}</text>')
        o.append('</g>')
        o.append(f'<path class="flow" d="M295 {mid:.0f} H326" fill="none" stroke="{c["amber"]}" stroke-width="3"/>')
        mids.append(mid)
        for i, (plugin, cmd) in enumerate(members):
            py = top + i * (row_h + row_gap)
            pm = py + row_h / 2
            o.append(f'<path d="M620 {mid:.0f} C650 {mid:.0f} 650 {pm:.0f} 680 {pm:.0f}" fill="none" stroke="{c[key]}" stroke-width="2"/>')
            o.append(f'<rect x="680" y="{py}" width="270" height="{row_h}" rx="10" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>')
            o.append(f'<circle cx="700" cy="{pm:.0f}" r="5" fill="{c[key]}"/>')
            o.append(f'<text x="716" y="{pm + 6:.0f}" font-size="17" fill="{c["fg"]}" font-family="{MONO}">{plugin}</text>')
            o.append(f'<path class="flow" d="M950 {pm:.0f} H982" fill="none" stroke="{c["line"]}" stroke-width="2"/>')
            o.append(f'<text x="990" y="{pm + 6:.0f}" font-size="15" fill="{c["muted"]}" font-family="{MONO}">{esc(cmd)}</text>')
        y = top + bh + 30

    # planned bundles
    py = y + 6
    o.append(f'<text x="330" y="{py + 4}" font-size="15" fill="{c["muted"]}" font-weight="700" letter-spacing="1.5">PLANNED</text>')
    x = 330
    for name, key in PLANNED:
        w = 40 + len(name) * 11
        o.append(f'<rect x="{x}" y="{py + 16}" width="{w}" height="40" rx="10" fill="{c["track"]}" stroke="{c[key]}" stroke-width="1.5" stroke-dasharray="5 4"/>')
        o.append(f'<text x="{x + w / 2:.0f}" y="{py + 42}" font-size="16" fill="{c["fg"]}" text-anchor="middle" font-family="{MONO}">{name}</text>')
        x += w + 12
    o.append(f'<path d="M295 {max(mids):.0f} V{py + 36} H326" fill="none" stroke="{c["line"]}" stroke-width="2" stroke-dasharray="4 5"/>')
    o.append(f'<path d="M295 148 V{max(mids):.0f}" fill="none" stroke="{c["amber"]}" stroke-width="3"/>')
    o.append(f'<text x="40" y="{H - 30}" font-size="17" fill="{c["muted"]}">Install one plugin, one bundle, or all-pack. '
             f'A bundle only adds dependencies, so every command keeps its plugin name.</text>')
    assert py + 60 < H - 50, py
    o.append('</g></svg>')
    return "".join(o)


def main():
    for theme, c in THEMES.items():
        out = HERE / f"how-it-fits-{theme}.svg"
        out.write_text(fits(c) + "\n", encoding="utf-8")
        print("wrote", out.relative_to(ROOT))
        for skill, spec in FLOWS.items():
            d = ROOT / "plugins" / skill / "docs" / "images"
            d.mkdir(parents=True, exist_ok=True)
            out = d / f"flow-{theme}.svg"
            out.write_text(flow(c, **spec) + "\n", encoding="utf-8")
            print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
