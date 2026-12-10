#!/usr/bin/env python3
"""Generate the animated README banner (hero-light.svg, hero-dark.svg).

Same layout and motion vocabulary as the gaugeloom hero. Edit the data
below (packs, chips) and run: python3 docs/images/make_hero.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent
SANS = "Inter,'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "Menlo,Consolas,'DejaVu Sans Mono',monospace"

THEMES = {
    "dark": dict(
        bg="#0d1117", panel="#0f141b", card="#161b22", line="#3b4655", track="#1c232d",
        fg="#f1f5f9", muted="#b6c2d4", accent="#2dd4bf", accent_bg="#0b2a28",
        amber="#fbbf24", amber_bg="#2a1d08", blue="#60a5fa", blue_bg="#0f1f3a",
        violet="#a78bfa", violet_bg="#211a3a", rose="#f87171", rose_bg="#3a1414",
        grey="#94a3b8", green="#4ade80", green_bg="#0d2a17",
    ),
    "light": dict(
        bg="#ffffff", panel="#ffffff", card="#f8fafc", line="#cbd5e1", track="#f1f5f9",
        fg="#0f172a", muted="#475569", accent="#0f766e", accent_bg="#e6f6f4",
        amber="#b45309", amber_bg="#fff4e5", blue="#1d4ed8", blue_bg="#e8efff",
        violet="#6d28d9", violet_bg="#f1ebff", rose="#b91c1c", rose_bg="#fdecec",
        grey="#64748b", green="#15803d", green_bg="#e9f8ee",
    ),
}

# (bundle, role colour key, member summary, status)
PACKS = [
    ("architect-pack", "accent", "archwyn · archsmith", "ready"),
    ("devops-pack", "blue", "cicd · terraform · gitops · containers", "ready"),
    ("security-pack", "rose", "threat models · secure code review", "ready"),
    ("compliance-pack", "green", "SOC 2 · ISO 27001 · audit evidence", "ready"),
    ("sre-pack", "amber", "incidents · SLOs · runbooks", "next"),
    ("qa-pack", "violet", "test strategy · e2e · contracts", "planned"),
]
CHIPS = [("Architect", "accent"), ("DevOps", "blue"), ("SRE", "amber"), ("QA", "violet"), ("Security", "rose"),
         ("Compliance", "green")]
CARD_H = 62
CATALOG = ["archwyn", "archsmith", "cicd-pipeline", "terraform-review", "gitops", "container-hardening",
           "threat-model", "appsec-review", "compliance-gap", "audit-evidence"]

STYLE = """
.up{animation:up .6s cubic-bezier(.2,.7,.2,1) both}
.flow{stroke-dasharray:10 8;animation:flow 1.2s linear infinite}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.4s ease-in-out infinite}
.blink{animation:blink 1.1s steps(1) infinite}
.install{transform-box:fill-box;transform-origin:left center;animation:install 6s cubic-bezier(.4,0,.2,1) infinite}
.spin{transform-box:fill-box;transform-origin:center;animation:spin 1.4s linear infinite}
.shine{animation:shine 4.5s ease-in-out infinite}
@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes flow{to{stroke-dashoffset:-18}}
@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}
@keyframes blink{50%{opacity:0}}
@keyframes install{0%{transform:scaleX(0)}55%,85%{transform:scaleX(1)}100%{transform:scaleX(1);opacity:0}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes shine{0%,100%{opacity:.35}50%{opacity:1}}
@media (prefers-reduced-motion: reduce){*{animation:none!important}}
"""


def build(t):
    c = THEMES[t]
    o = []
    a = o.append
    label = ("armory: Claude skills for the whole platform team, from architect to "
             "DevOps, SRE, QA, security and compliance, in one Claude Code plugin marketplace")
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 640" width="1400" height="640" '
      f'role="img" aria-label="{label}"><title>{label}</title><style>{STYLE}</style>')
    a(f'<rect width="1400" height="640" fill="{c["bg"]}"/><g font-family="{SANS}">')

    # Command pill with blinking cursor
    a(f'<rect x="40" y="60" width="470" height="54" rx="27" fill="{c["accent_bg"]}" stroke="{c["accent"]}" stroke-width="2"/>')
    a(f'<text x="64" y="95" font-size="22" fill="{c["accent"]}" font-family="{MONO}">'
      f'/plugin install all-pack@armory</text>')
    a(f'<rect class="blink" x="482" y="74" width="3" height="28" fill="{c["accent"]}"/>')

    # Wordmark and copy
    a(f'<text x="36" y="236" font-size="112" fill="{c["fg"]}" font-weight="800" letter-spacing="-4">'
      f'arm<tspan fill="{c["accent"]}">ory</tspan></text>')
    for i, line in enumerate(["Skills for the whole", "platform team, in one", "plugin marketplace"]):
        a(f'<text x="40" y="{300 + 42 * i}" font-size="34" fill="{c["fg"]}" font-weight="700">{line}</text>')
    for i, line in enumerate(["Claude Code skills and role bundles.",
                              "Install one skill, one role pack, or",
                              "the whole team with a single command."]):
        a(f'<text x="40" y="{444 + 34 * i}" font-size="24" fill="{c["muted"]}">{line}</text>')

    # Role chips
    x = 40
    for name, key in CHIPS:
        w = 44 + int(len(name) * 12)
        a(f'<rect x="{x}" y="562" width="{w}" height="40" rx="8" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>')
        a(f'<circle cx="{x + 16}" cy="582" r="5" fill="{c[key]}"/>')
        a(f'<text x="{x + 28}" y="589" font-size="20" fill="{c["fg"]}">{name}</text>')
        x += w + 8

    # marketplace.json card feeding the panel
    card_h = 64 + 24 * len(CATALOG)
    card_y = 310 - card_h // 2
    a(f'<rect x="616" y="{card_y}" width="244" height="{card_h}" rx="14" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>')
    a(f'<text x="634" y="{card_y + 38}" font-size="20" fill="{c["fg"]}" font-weight="700" font-family="{MONO}">marketplace.json</text>')
    for i, name in enumerate(CATALOG):
        a(f'<text x="634" y="{card_y + 70 + 24 * i}" font-size="16" fill="{c["muted"]}" font-family="{MONO}">{name}</text>')
    a(f'<path class="flow" d="M860 310 H894" fill="none" stroke="{c["amber"]}" stroke-width="4"/>')
    a(f'<path d="M884 300 L898 310 L884 320" fill="none" stroke="{c["amber"]}" stroke-width="4"/>')

    # Right panel: bundles
    a(f'<rect x="900" y="30" width="470" height="580" rx="16" fill="{c["panel"]}" stroke="{c["accent"]}" stroke-width="3"/>')
    a(f'<rect x="914" y="12" width="264" height="30" fill="{c["bg"]}"/>')
    a(f'<text x="924" y="37" font-size="24" fill="{c["accent"]}" font-weight="700">Marketplace: armory</text>')

    y = 60
    for i, (name, key, members, status) in enumerate(PACKS):
        delay = f'style="animation-delay:{0.15 + 0.12 * i:.2f}s"'
        a(f'<g class="up" {delay}>')
        a(f'<rect x="924" y="{y}" width="432" height="{CARD_H}" rx="12" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>')
        a(f'<rect x="924" y="{y}" width="8" height="{CARD_H}" rx="4" fill="{c[key]}"/>')
        a(f'<text x="948" y="{y + 28}" font-size="20" fill="{c["fg"]}" font-weight="700" font-family="{MONO}">{name}</text>')
        a(f'<text x="948" y="{y + 52}" font-size="15" fill="{c["muted"]}">{members}</text>')
        if status == "ready":
            a(f'<rect x="1238" y="{y + 10}" width="104" height="28" rx="14" fill="{c["accent_bg"]}" stroke="{c["accent"]}" stroke-width="1.5"/>')
            a(f'<path d="M1252 {y + 24} l6 6 l11 -12" fill="none" stroke="{c["accent"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
            a(f'<text x="1308" y="{y + 30}" font-size="14" fill="{c["accent"]}" font-weight="800" text-anchor="middle">READY</text>')
        elif status == "next":
            a(f'<g class="pulse"><rect x="1238" y="{y + 10}" width="104" height="28" rx="14" fill="{c["amber_bg"]}" stroke="{c["amber"]}" stroke-width="1.5"/>')
            a(f'<text x="1290" y="{y + 30}" font-size="14" fill="{c["amber"]}" font-weight="800" text-anchor="middle">NEXT</text></g>')
            a(f'<circle class="spin" cx="1326" cy="{y + 50}" r="8" fill="none" stroke="{c["amber"]}" stroke-width="3" stroke-dasharray="30 20"/>')
        else:
            a(f'<rect x="1238" y="{y + 10}" width="104" height="28" rx="14" fill="{c["track"]}" stroke="{c["grey"]}" stroke-width="1.5"/>')
            a(f'<text x="1290" y="{y + 30}" font-size="14" fill="{c["grey"]}" font-weight="800" text-anchor="middle">PLANNED</text>')
        a('</g>')
        y += CARD_H + 10

    # Install progress
    a(f'<text x="924" y="540" font-size="19" fill="{c["muted"]}">Installing all-pack</text>')
    a(f'<rect x="924" y="556" width="432" height="16" rx="8" fill="{c["track"]}"/>')
    a(f'<rect class="install" x="924" y="556" width="432" height="16" rx="8" fill="{c["accent"]}"/>')
    a(f'<text class="shine" x="1356" y="540" font-size="19" fill="{c["fg"]}" font-weight="700" text-anchor="end">'
      f'{len(CATALOG)} skills · {sum(p[3] == "ready" for p in PACKS) + 1} bundles</text>')
    a(f'<text x="924" y="596" font-size="16" fill="{c["muted"]}" font-family="{MONO}">/plugin marketplace add nubeninja/armory</text>')

    a('</g></svg>')
    return "".join(o)


if __name__ == "__main__":
    for theme in THEMES:
        (OUT / f"hero-{theme}.svg").write_text(build(theme) + "\n", encoding="utf-8")
        print(f"wrote hero-{theme}.svg")
