#!/usr/bin/env python3
"""
generate_pptx.py - Build an editable, consulting-style PowerPoint deck from a JSON/YAML spec.

Maturity: PRODUCTION-READY utility for generating draft decks (output still needs human review).

Usage:
    python generate_pptx.py deck.json -o proposal.pptx [--theme consulting|aws|azure|gcp|mono]
    python generate_pptx.py --example > deck.json      # print a complete sample spec
    python generate_pptx.py --list-types               # list supported slide types

Requires: python-pptx (pip install python-pptx); PyYAML only for .yaml/.yml specs.

Every element is a native PowerPoint object (text boxes, tables, shapes, connectors), so the
deck stays fully editable. See references/powerpoint-design.md for the spec reference.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData  # noqa: F401  (kept for users extending charts)
    from pptx.dml.color import RGBColor
    from pptx.enum.dml import MSO_LINE_DASH_STYLE
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Inches, Pt
except ImportError:  # pragma: no cover
    sys.stderr.write("python-pptx is required: pip install python-pptx\n")
    sys.exit(2)

# --------------------------------------------------------------------------------------
# Themes (generic colours; no provider logos or trademarks)
# --------------------------------------------------------------------------------------
THEMES = {
    "consulting": {"primary": "1F2A44", "accent": "0FA3B1", "accent2": "F2A541", "text": "1F2933",
                   "muted": "6B7280", "light": "F3F5F8", "line": "CBD2D9", "font": "Calibri"},
    "aws": {"primary": "232F3E", "accent": "FF9900", "accent2": "1A9C3E", "text": "16191F",
            "muted": "5F6B7A", "light": "F2F3F3", "line": "D5DBDB", "font": "Calibri"},
    "azure": {"primary": "0B2A4A", "accent": "0078D4", "accent2": "50E6FF", "text": "1B1B1B",
              "muted": "605E5C", "light": "F3F2F1", "line": "C8C6C4", "font": "Calibri"},
    "gcp": {"primary": "202124", "accent": "1A73E8", "accent2": "34A853", "text": "202124",
            "muted": "5F6368", "light": "F1F3F4", "line": "DADCE0", "font": "Calibri"},
    "mono": {"primary": "111111", "accent": "444444", "accent2": "888888", "text": "111111",
             "muted": "666666", "light": "F2F2F2", "line": "CCCCCC", "font": "Calibri"},
}
STATUS = {"H": "D64545", "M": "F2A541", "L": "3BA55C"}
KIND_FILL = {  # node kind -> (fill key or hex, text colour)
    "service": ("FFFFFF", "text"), "database": ("E8F4F8", "text"), "external": ("F3F5F8", "muted"),
    "person": ("FFFFFF", "text"), "security": ("FDF1E3", "text"), "queue": ("EEF2FF", "text"),
    "storage": ("E8F4F8", "text"), "firewall": ("FDECEC", "text"),
}

SLIDE_W, SLIDE_H = Inches(13.333), Inches(7.5)
MARGIN_L, CONTENT_TOP = Inches(0.6), Inches(1.45)
CONTENT_W, CONTENT_H = Inches(12.13), Inches(5.25)


def rgb(hex_str: str) -> RGBColor:
    return RGBColor.from_string(hex_str.lstrip("#").upper())


class Deck:
    def __init__(self, spec: dict, theme_name: str | None = None):
        self.spec = spec
        name = theme_name or spec.get("theme", "consulting")
        self.t = dict(THEMES.get(name, THEMES["consulting"]))
        self.t.update(spec.get("theme_overrides", {}))
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = SLIDE_W, SLIDE_H
        self.blank = self.prs.slide_layouts[6]
        self.footer = spec.get("footer", "")
        self.n = 0
        cp = self.prs.core_properties
        cp.title = spec.get("title", "Presentation")
        cp.author = spec.get("author", "")
        cp.subject = spec.get("subject", "Cloud architecture proposal")

    # ---------------------------------------------------------------- primitives
    def c(self, key: str) -> RGBColor:
        return rgb(self.t.get(key, key))

    def text(self, slide, x, y, w, h, text, size=16, bold=False, color="text", align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, italic=False, wrap=True):
        tb = slide.shapes.add_textbox(x, y, w, h)
        tf = tb.text_frame
        tf.word_wrap = wrap
        tf.vertical_anchor = anchor
        for m in ("margin_left", "margin_right"):
            setattr(tf, m, Inches(0.05))
        lines = text if isinstance(text, list) else [text]
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            r = p.add_run()
            r.text = str(line)
            self._font(r.font, size, bold, color, italic)
        return tb

    def _font(self, font, size, bold=False, color="text", italic=False):
        font.name = self.t["font"]
        font.size = Pt(size)
        font.bold = bold
        font.italic = italic
        font.color.rgb = self.c(color)

    def box(self, slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, dash=False, line_w=1.0):
        s = slide.shapes.add_shape(shape, x, y, w, h)
        if fill:
            s.fill.solid()
            s.fill.fore_color.rgb = self.c(fill)
        else:
            s.fill.background()
        if line:
            s.line.color.rgb = self.c(line)
            s.line.width = Pt(line_w)
            if dash:
                s.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        else:
            s.line.fill.background()
        s.shadow.inherit = False
        if s.has_text_frame:
            s.text_frame.word_wrap = True
        return s

    def shape_text(self, s, lines, size=12, bold_first=True, color="text", align=PP_ALIGN.CENTER):
        tf = s.text_frame
        tf.clear()
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
            setattr(tf, m, Inches(0.04))
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            r = p.add_run()
            r.text = str(line)
            self._font(r.font, size if i == 0 else max(size - 2, 8), bold_first and i == 0, color)

    def bullets(self, slide, x, y, w, h, items, size=18):
        tb = slide.shapes.add_textbox(x, y, w, h)
        tf = tb.text_frame
        tf.word_wrap = True
        total = sum(len(i if isinstance(i, str) else i.get("text", "")) for i in items)
        if total > 700 or len(items) > 8:
            size = min(size, 14)
        elif total > 450 or len(items) > 6:
            size = min(size, 16)
        for i, item in enumerate(items):
            level = 0
            if isinstance(item, dict):
                level, item = int(item.get("level", 0)), item.get("text", "")
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.level = min(level, 4)
            p.space_after = Pt(8 if level == 0 else 4)
            r = p.add_run()
            r.text = ("•  " if level == 0 else "–  ") + str(item)
            self._font(r.font, size - 2 * level, False, "text" if level == 0 else "muted")
        return tb

    def new_slide(self, s: dict, title: str | None = None, show_chrome=True):
        slide = self.prs.slides.add_slide(self.blank)
        self.n += 1
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = rgb("FFFFFF")
        if show_chrome:
            if title:
                self.box(slide, MARGIN_L, Inches(0.42), Inches(0.12), Inches(0.62), fill="accent")
                self.text(slide, MARGIN_L + Inches(0.25), Inches(0.3), Inches(11.9), Inches(0.9), title,
                          size=26 if len(title) < 80 else 22, bold=True, color="primary", anchor=MSO_ANCHOR.MIDDLE)
            self._footer(slide, s.get("source"))
        if s.get("notes"):
            slide.notes_slide.notes_text_frame.text = str(s["notes"])
        return slide

    def _footer(self, slide, source=None):
        y = Inches(7.0)
        line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, MARGIN_L, y - Inches(0.05),
                                          MARGIN_L + CONTENT_W, y - Inches(0.05))
        line.line.color.rgb = self.c("line")
        line.line.width = Pt(0.75)
        left = " | ".join(x for x in [source and f"Source: {source}", self.footer] if x)
        if left:
            self.text(slide, MARGIN_L, y, Inches(11), Inches(0.35), left, size=10, color="muted")
        self.text(slide, Inches(12.0), y, Inches(0.73), Inches(0.35), str(self.n), size=10, color="muted",
                  align=PP_ALIGN.RIGHT)

    # ---------------------------------------------------------------- slide types
    def s_title(self, s):
        slide = self.new_slide(s, show_chrome=False)
        self.box(slide, 0, 0, SLIDE_W, SLIDE_H, fill="primary")
        self.box(slide, MARGIN_L, Inches(2.35), Inches(1.2), Inches(0.1), fill="accent")
        self.text(slide, MARGIN_L, Inches(2.6), Inches(11.5), Inches(1.6), s.get("title", ""), size=40,
                  bold=True, color="FFFFFF")
        if s.get("subtitle"):
            self.text(slide, MARGIN_L, Inches(4.2), Inches(11.5), Inches(0.9), s["subtitle"], size=20, color="D9E2EC")
        meta = "   |   ".join(x for x in [s.get("presenter"), s.get("date")] if x)
        if meta:
            self.text(slide, MARGIN_L, Inches(6.3), Inches(11.5), Inches(0.5), meta, size=14, color="BCCCDC")

    def s_section(self, s):
        slide = self.new_slide(s, show_chrome=False)
        self.box(slide, 0, 0, Inches(4.2), SLIDE_H, fill="primary")
        self.box(slide, Inches(4.2), 0, Inches(0.12), SLIDE_H, fill="accent")
        self.text(slide, Inches(4.9), Inches(2.7), Inches(7.8), Inches(1.4), s.get("title", ""), size=36,
                  bold=True, color="primary")
        if s.get("subtitle"):
            self.text(slide, Inches(4.9), Inches(4.1), Inches(7.8), Inches(1.0), s["subtitle"], size=18, color="muted")
        self._footer(slide, s.get("source"))

    def s_bullets(self, s):
        slide = self.new_slide(s, s.get("title"))
        callout = s.get("callout")
        w = Inches(7.7) if callout else CONTENT_W
        self.bullets(slide, MARGIN_L, CONTENT_TOP, w, CONTENT_H, s.get("bullets", []))
        if callout:
            x = MARGIN_L + Inches(8.1)
            lines = callout if isinstance(callout, list) else [callout]
            ch = min(CONTENT_H, Inches(0.7) + Inches(0.45) * sum(1 + len(str(x)) // 32 for x in lines))
            b = self.box(slide, x, CONTENT_TOP, Inches(4.03), ch, fill="light", line="accent", line_w=1.5)
            self.shape_text(b, lines, size=16, color="primary", align=PP_ALIGN.LEFT)

    def s_two_column(self, s):
        slide = self.new_slide(s, s.get("title"))
        colw = Inches(5.85)
        for i, side in enumerate(("left", "right")):
            x = MARGIN_L + i * (colw + Inches(0.43))
            hdr = self.box(slide, x, CONTENT_TOP, colw, Inches(0.55), fill="primary" if i == 0 else "accent")
            self.shape_text(hdr, [s.get(f"{side}_title", "")], size=16, color="FFFFFF")
            self.bullets(slide, x, CONTENT_TOP + Inches(0.7), colw, CONTENT_H - Inches(0.7), s.get(side, []), size=16)

    def s_table(self, s):
        slide = self.new_slide(s, s.get("title"))
        self._table(slide, s.get("columns", []), s.get("rows", []), s.get("col_widths"), s.get("highlight_row"))

    def _table(self, slide, cols, rows, widths=None, highlight=None, y=None, h=None, status_cols=()):
        nrows, ncols = len(rows) + 1, max(1, len(cols))
        y = y or CONTENT_TOP
        h = h or min(CONTENT_H, Inches(0.5) * nrows)
        gt = slide.shapes.add_table(nrows, ncols, MARGIN_L, y, CONTENT_W, h)
        tbl = gt.table
        widths = widths or [1] * ncols
        total = float(sum(widths))
        for i, wv in enumerate(widths[:ncols]):
            tbl.columns[i].width = Emu(int(CONTENT_W * (wv / total)))
        size = 12 if nrows <= 7 and ncols <= 5 else 10
        for ci, name in enumerate(cols):
            self._cell(tbl.cell(0, ci), name, size, True, "FFFFFF", self.t["primary"])
        for ri, row in enumerate(rows, start=1):
            fill = self.t["light"] if ri % 2 == 0 else "FFFFFF"
            if highlight is not None and ri - 1 == highlight:
                fill = "E0F5F7"
            for ci in range(ncols):
                val = row[ci] if ci < len(row) else ""
                cfill, ccolor, bold = fill, "text", False
                if ci in status_cols and str(val).strip()[:1].upper() in STATUS:
                    cfill, ccolor, bold = STATUS[str(val).strip()[:1].upper()], "FFFFFF", True
                self._cell(tbl.cell(ri, ci), val, size, bold, ccolor, cfill)
        return gt

    def _cell(self, cell, value, size, bold, color, fill):
        cell.fill.solid()
        cell.fill.fore_color.rgb = rgb(fill)
        cell.margin_left = cell.margin_right = Inches(0.06)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        tf.text = ""
        r = tf.paragraphs[0].add_run()
        r.text = str(value)
        self._font(r.font, size, bold, color)

    def s_architecture(self, s):
        """Native, editable diagram. Coordinates are grid units: 12 columns x 6 rows."""
        slide = self.new_slide(s, s.get("title"))
        gx, gy = CONTENT_W / 12.0, CONTENT_H / 6.0

        def rect(o, pad=0.0):
            x = MARGIN_L + int(gx * float(o.get("x", 0))) + Inches(pad)
            y = CONTENT_TOP + int(gy * float(o.get("y", 0))) + Inches(pad)
            w = int(gx * float(o.get("w", 2))) - Inches(2 * pad)
            h = int(gy * float(o.get("h", 1))) - Inches(2 * pad)
            return x, y, w, h

        for g in s.get("groups", []):
            x, y, w, h = rect(g)
            self.box(slide, x, y, w, h, fill=g.get("fill"), line=g.get("line", "muted"), dash=True, line_w=1.25)
            self.text(slide, x + Inches(0.08), y + Inches(0.02), w - Inches(0.16), Inches(0.32),
                      g.get("label", ""), size=11, bold=True, color="muted")
        shapes = {}
        for nd in s.get("nodes", []):
            x, y, w, h = rect(nd, pad=0.08)
            kind = nd.get("kind", "service")
            fill, tcol = KIND_FILL.get(kind, KIND_FILL["service"])
            shape = {"database": MSO_SHAPE.CAN, "person": MSO_SHAPE.OVAL}.get(kind, MSO_SHAPE.ROUNDED_RECTANGLE)
            line = "accent" if kind in ("service", "queue") else ("D64545" if kind == "firewall" else "primary")
            b = self.box(slide, x, y, w, h, fill=fill, line=line, shape=shape, line_w=1.5,
                         dash=(kind == "external"))
            lines = [nd.get("label", nd["id"])] + ([nd["sub"]] if nd.get("sub") else [])
            self.shape_text(b, lines, size=12, color=tcol)
            shapes[nd["id"]] = (b, (x, y, w, h), shape)
        for e in s.get("edges", []):
            if e.get("from") not in shapes or e.get("to") not in shapes:
                raise ValueError(f"architecture edge references unknown node: {e}")
            self._edge(slide, shapes[e["from"]], shapes[e["to"]], e.get("label"), e.get("style", "sync"))

    def _edge(self, slide, a, b, label, style):
        sa, (ax, ay, aw, ah), ka = a
        sb, (bx, by, bw, bh), kb = b
        acx, acy, bcx, bcy = ax + aw / 2, ay + ah / 2, bx + bw / 2, by + bh / 2
        dx, dy = bcx - acx, bcy - acy
        if abs(dx) * 0.6 >= abs(dy):  # horizontal-ish: right->left
            if dx >= 0:
                p1, p2, sa_i, sb_i = (ax + aw, acy), (bx, bcy), 3, 1
            else:
                p1, p2, sa_i, sb_i = (ax, acy), (bx + bw, bcy), 1, 3
        else:
            if dy >= 0:
                p1, p2, sa_i, sb_i = (acx, ay + ah), (bcx, by), 2, 0
            else:
                p1, p2, sa_i, sb_i = (acx, ay), (bcx, by + bh), 0, 2
        conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, int(p1[0]), int(p1[1]), int(p2[0]), int(p2[1]))
        # Glue to rectangles so the diagram stays connected when boxes move (rect sites: 0 top,1 left,2 bottom,3 right)
        if ka == MSO_SHAPE.ROUNDED_RECTANGLE:
            conn.begin_connect(sa, sa_i)
        if kb == MSO_SHAPE.ROUNDED_RECTANGLE:
            conn.end_connect(sb, sb_i)
        conn.line.color.rgb = self.c("primary")
        conn.line.width = Pt(1.5)
        if style == "async":
            conn.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        ln = conn.line._get_or_add_ln()
        tail = ln.find(qn("a:tailEnd"))
        if tail is None:
            tail = ln.makeelement(qn("a:tailEnd"), {})
            ln.append(tail)
        tail.set("type", "triangle")
        tail.set("w", "med")
        tail.set("len", "med")
        if label:
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
            lw, lh = Inches(min(2.0, 0.3 + 0.075 * len(label))), Inches(0.28)
            ly = my - lh / 2
            if abs(p2[1] - p1[1]) < Inches(0.05) and abs(p2[0] - p1[0]) < lw + Inches(0.3):
                ly = my - lh - Inches(0.04)  # short horizontal edge: put the label above the arrow
            t = self.box(slide, int(mx - lw / 2), int(ly), lw, lh, fill="FFFFFF")
            self.shape_text(t, [label], size=9, bold_first=False, color="muted")

    def s_roadmap(self, s):
        slide = self.new_slide(s, s.get("title"))
        periods = s.get("periods", [])
        lanes = s.get("lanes", [])
        np_ = max(1, len(periods))
        label_w = Inches(2.3)
        col_w = (CONTENT_W - label_w) / np_
        hdr_h = Inches(0.45)
        ms = s.get("milestones", [])
        avail = CONTENT_H - hdr_h - (Inches(0.7) if ms else 0)
        lane_h = min(Inches(0.95), avail / max(1, len(lanes)))
        for i, p in enumerate(periods):
            x = MARGIN_L + label_w + int(col_w * i)
            b = self.box(slide, x, CONTENT_TOP, int(col_w) - Inches(0.03), hdr_h, fill="primary")
            self.shape_text(b, [p], size=12, color="FFFFFF")
        for li, lane in enumerate(lanes):
            y = CONTENT_TOP + hdr_h + Inches(0.08) + int(lane_h * li)
            bg = self.box(slide, MARGIN_L, y, CONTENT_W, int(lane_h) - Inches(0.06), fill="light" if li % 2 == 0 else None)
            bg.line.fill.background()
            self.text(slide, MARGIN_L + Inches(0.05), y, label_w - Inches(0.1), int(lane_h) - Inches(0.06),
                      lane.get("name", ""), size=13, bold=True, color="primary", anchor=MSO_ANCHOR.MIDDLE)
            for item in lane.get("items", []):
                st, en = float(item.get("start", 0)), float(item.get("end", 1))
                x = MARGIN_L + label_w + int(col_w * st) + Inches(0.04)
                w = int(col_w * (en - st)) - Inches(0.08)
                b = self.box(slide, x, y + Inches(0.12), w, int(lane_h) - Inches(0.3),
                             fill=item.get("color", "accent"), shape=MSO_SHAPE.ROUNDED_RECTANGLE)
                self.shape_text(b, [item.get("label", "")], size=11, bold_first=False, color="FFFFFF")
        if ms:
            y = CONTENT_TOP + hdr_h + Inches(0.12) + int(lane_h * len(lanes))
            for m in ms:
                at = float(m.get("at", 0))
                cx = MARGIN_L + label_w + int(col_w * at)
                self.box(slide, cx - Inches(0.13), y, Inches(0.26), Inches(0.26), fill="accent2", shape=MSO_SHAPE.DIAMOND)
                self.text(slide, cx - Inches(1.0), y + Inches(0.28), Inches(2.0), Inches(0.35), m.get("label", ""),
                          size=10, color="text", align=PP_ALIGN.CENTER)

    def s_decision(self, s):
        slide = self.new_slide(s, s.get("title"))
        y = CONTENT_TOP
        if s.get("question"):
            q = self.box(slide, MARGIN_L, y, CONTENT_W, Inches(0.6), fill="light")
            self.shape_text(q, ["Decision: " + s["question"]], size=15, color="primary", align=PP_ALIGN.LEFT)
            y += Inches(0.75)
        opts = s.get("options", [])
        n = max(1, len(opts))
        gap = Inches(0.25)
        w = int((CONTENT_W - gap * (n - 1)) / n)
        h = Inches(3.3) if s.get("rationale") else Inches(4.3)
        for i, o in enumerate(opts):
            x = MARGIN_L + i * (w + gap)
            rec = bool(o.get("recommended"))
            self.box(slide, x, y, w, h, fill="FFFFFF", line="accent" if rec else "line", line_w=2.5 if rec else 1)
            hdr = self.box(slide, x, y, w, Inches(0.55), fill="accent" if rec else "primary")
            self.shape_text(hdr, [o.get("name", "") + ("  (Recommended)" if rec else "")], size=14, color="FFFFFF")
            items = [f"+ {p}" for p in o.get("pros", [])] + [f"− {c}" for c in o.get("cons", [])]
            tb = slide.shapes.add_textbox(x + Inches(0.1), y + Inches(0.65), w - Inches(0.2), h - Inches(0.75))
            tf = tb.text_frame
            tf.word_wrap = True
            for k, it in enumerate(items):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                p.space_after = Pt(4)
                r = p.add_run()
                r.text = it
                self._font(r.font, 12 if len(items) > 6 else 13, False, "3BA55C" if it.startswith("+") else "B83232")
        if s.get("rationale"):
            ry = y + h + Inches(0.15)
            b = self.box(slide, MARGIN_L, ry, CONTENT_W, CONTENT_TOP + CONTENT_H - ry, fill="light", line="accent")
            self.shape_text(b, ["Why: " + s["rationale"]], size=13, bold_first=False, color="primary", align=PP_ALIGN.LEFT)

    def s_risks(self, s):
        slide = self.new_slide(s, s.get("title"))
        rows = [[r.get("risk", ""), r.get("likelihood", ""), r.get("impact", ""), r.get("mitigation", ""),
                 r.get("owner", "")] for r in s.get("risks", [])]
        self._table(slide, ["Risk", "Likelihood", "Impact", "Mitigation", "Owner"], rows,
                    widths=[4, 1.2, 1.2, 4.6, 1.5], status_cols=(1, 2))

    def s_metrics(self, s):
        slide = self.new_slide(s, s.get("title"))
        ms = s.get("metrics", [])[:4]
        n = max(1, len(ms))
        gap = Inches(0.3)
        w = int((CONTENT_W - gap * (n - 1)) / n)
        for i, m in enumerate(ms):
            x = MARGIN_L + i * (w + gap)
            self.box(slide, x, CONTENT_TOP + Inches(0.4), w, Inches(3.4), fill="light")
            self.box(slide, x, CONTENT_TOP + Inches(0.4), w, Inches(0.1), fill="accent")
            self.text(slide, x, CONTENT_TOP + Inches(0.8), w, Inches(1.2), m.get("value", ""), size=36, bold=True,
                      color="primary", align=PP_ALIGN.CENTER)
            self.text(slide, x + Inches(0.15), CONTENT_TOP + Inches(2.05), w - Inches(0.3), Inches(0.8),
                      m.get("label", ""), size=15, bold=True, color="text", align=PP_ALIGN.CENTER)
            if m.get("note"):
                self.text(slide, x + Inches(0.15), CONTENT_TOP + Inches(2.85), w - Inches(0.3), Inches(0.9),
                          m["note"], size=11, color="muted", align=PP_ALIGN.CENTER)
        if s.get("caption"):
            self.text(slide, MARGIN_L, CONTENT_TOP + Inches(4.1), CONTENT_W, Inches(1.0), s["caption"], size=13,
                      color="muted", italic=True)

    def s_quote(self, s):
        slide = self.new_slide(s, s.get("title"))
        self.text(slide, Inches(1.5), Inches(2.3), Inches(10.3), Inches(2.4), "“" + s.get("quote", "") + "”",
                  size=28, italic=True, color="primary", align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        if s.get("attribution"):
            self.text(slide, Inches(1.5), Inches(4.9), Inches(10.3), Inches(0.5), "— " + s["attribution"],
                      size=16, color="muted", align=PP_ALIGN.CENTER)

    def s_closing(self, s):
        slide = self.new_slide(s, s.get("title", "Next steps"))
        items = s.get("bullets", [])
        tb = slide.shapes.add_textbox(MARGIN_L, CONTENT_TOP, Inches(8.5), CONTENT_H)
        tf = tb.text_frame
        tf.word_wrap = True
        for i, it in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(10)
            r = p.add_run()
            r.text = f"{i + 1}.  {it}"
            self._font(r.font, 18, False, "text")
        if s.get("contact"):
            b = self.box(slide, MARGIN_L + Inches(9.0), CONTENT_TOP, Inches(3.13), Inches(2.2), fill="primary")
            lines = s["contact"] if isinstance(s["contact"], list) else [s["contact"]]
            self.shape_text(b, lines, size=14, color="FFFFFF")

    TYPES = ("title", "section", "bullets", "two_column", "table", "architecture", "roadmap", "decision",
             "risks", "metrics", "quote", "closing")

    def build(self):
        for i, s in enumerate(self.spec.get("slides", []), start=1):
            typ = s.get("type", "bullets")
            fn = getattr(self, f"s_{typ}", None)
            if fn is None:
                raise ValueError(f"slide {i}: unknown type '{typ}'. Supported: {', '.join(self.TYPES)}")
            fn(s)
        return self.prs


def check(prs) -> list[str]:
    """Basic layout lint: shapes must lie within the slide."""
    problems = []
    for i, slide in enumerate(prs.slides, start=1):
        for sh in slide.shapes:
            if sh.left is None or sh.width is None:
                continue
            if sh.left < 0 or sh.top < 0 or sh.left + sh.width > SLIDE_W + Inches(0.01) or \
                    sh.top + sh.height > SLIDE_H + Inches(0.01):
                problems.append(f"slide {i}: shape '{sh.name}' extends beyond slide bounds")
    return problems


def load_spec(path: str) -> dict:
    p = Path(path)
    raw = p.read_text(encoding="utf-8")
    if p.suffix.lower() in (".yaml", ".yml"):
        try:
            import yaml
        except ImportError:
            sys.exit("PyYAML is required for YAML specs: pip install pyyaml")
        return yaml.safe_load(raw)
    return json.loads(raw)


EXAMPLE = {
    "title": "Enterprise Cloud Platform Proposal",
    "author": "Archwyn",
    "theme": "consulting",
    "footer": "Acme Group (fictional example) | Draft for discussion",
    "slides": [
        {"type": "title", "title": "Enterprise Cloud Platform Proposal",
         "subtitle": "A governed AWS landing zone to exit the Frankfurt data center and accelerate delivery",
         "presenter": "Cloud Architecture Team", "date": "Draft v0.1"},
        {"type": "bullets", "title": "We recommend a governed AWS landing zone, then migrating in four waves",
         "bullets": ["Situation: data center contract ends in 24 months; 180 VMs across 42 applications (client inventory)",
                     "Recommendation: build an AWS landing zone with Control Tower, then rehost and replatform in waves",
                     "Value: avoid hardware refresh, cut environment lead time from weeks to hours, improve resilience",
                     "Cost: estimate ranges in this deck are unverified placeholders until priced in the AWS Pricing Calculator",
                     "Decision today: approve Phase 0 and 1 (mobilize + foundation)"],
         "callout": ["Decision requested", "Approve foundation phase", "Start circuit procurement now"],
         "source": "Client CMDB extract (unverified), discovery interviews",
         "notes": "Lead with the ask. Numbers come from the client inventory and must be reconciled with discovery tooling."},
        {"type": "two_column", "title": "Today's estate limits speed and carries growing risk",
         "left_title": "Pain points", "left": ["Environment provisioning takes weeks (ticket-based)",
                                                "Hardware refresh due within the contract window",
                                                "Single data center; DR site is manual and untested",
                                                "Inconsistent security baselines across teams"],
         "right_title": "What the business needs", "right": ["Faster delivery for digital channels",
                                                              "Tested recovery for tier-1 systems",
                                                              "Clear cost allocation per business unit",
                                                              "Exit the data center before contract end"]},
        {"type": "decision", "title": "AWS single-cloud with an exit plan fits best; multi-cloud adds cost without a driver",
         "question": "Which target platform strategy?",
         "options": [
             {"name": "AWS primary", "recommended": True,
              "pros": ["Existing team skills and AWS enterprise agreement", "Mature landing zone tooling",
                       "One security and operations model"],
              "cons": ["Provider concentration risk", "Needs documented exit plan"]},
             {"name": "Azure primary", "pros": ["Microsoft licensing benefits", "Entra ID already used"],
              "cons": ["Team skills gap", "Re-training and new tooling"]},
             {"name": "Multi-cloud", "pros": ["Reduced concentration risk"],
              "cons": ["Two foundations to run", "Split discounts", "No regulatory driver identified"]}],
         "rationale": "Skills, existing agreement and time pressure favour one provider. Concentration risk is mitigated "
                      "with a tested exit plan, portable IaC and containers."},
        {"type": "architecture", "title": "Target landing zone separates security, network and workloads by account",
         "groups": [{"id": "org", "label": "AWS Organization (Control Tower)", "x": 0, "y": 0, "w": 12, "h": 3.85},
                    {"id": "mgmt", "label": "Management account", "x": 0.15, "y": 0.4, "w": 2.7, "h": 3.3},
                    {"id": "sec", "label": "Security OU", "x": 3.05, "y": 0.4, "w": 2.8, "h": 3.3},
                    {"id": "infra", "label": "Infrastructure OU", "x": 6.05, "y": 0.4, "w": 2.8, "h": 3.3},
                    {"id": "wl", "label": "Workloads OU", "x": 9.05, "y": 0.4, "w": 2.8, "h": 3.3}],
         "nodes": [{"id": "mgmt_acct", "label": "Management", "sub": "Identity Center, billing", "x": 0.35, "y": 0.9, "w": 2.3, "h": 1.1},
                   {"id": "log", "label": "Log Archive", "sub": "Org CloudTrail, Config", "x": 3.25, "y": 0.9, "w": 2.4, "h": 1.1},
                   {"id": "audit", "label": "Security Tooling", "sub": "Security Hub, GuardDuty", "x": 3.25, "y": 2.3, "w": 2.4, "h": 1.1, "kind": "security"},
                   {"id": "shared", "label": "Shared Services", "sub": "CI runners, artifacts", "x": 6.25, "y": 0.9, "w": 2.4, "h": 1.1},
                   {"id": "net", "label": "Network", "sub": "Transit Gateway, Network Firewall", "x": 6.25, "y": 2.3, "w": 2.4, "h": 1.1},
                   {"id": "prod", "label": "Prod accounts", "sub": "one per application", "x": 9.25, "y": 0.9, "w": 2.4, "h": 1.1},
                   {"id": "np", "label": "Non-prod accounts", "sub": "dev / test", "x": 9.25, "y": 2.3, "w": 2.4, "h": 1.1},
                   {"id": "idp", "label": "Corporate IdP", "sub": "SAML + SCIM", "x": 0.35, "y": 4.5, "w": 2.3, "h": 1.1, "kind": "external"},
                   {"id": "dc", "label": "On-prem data center", "sub": "Direct Connect + VPN backup", "x": 6.25, "y": 4.5, "w": 2.4, "h": 1.1, "kind": "external"}],
         "edges": [{"from": "idp", "to": "mgmt_acct", "label": "SSO federation"},
                   {"from": "dc", "to": "net", "label": "BGP"},
                   {"from": "net", "to": "np", "label": "TGW attach"},
                   {"from": "net", "to": "prod", "label": "TGW attach"}],
         "source": "Proposed design; all accounts send CloudTrail and Config data to Log Archive (not drawn)",
         "notes": "Simplified view. Arrows show the main relationships; full network detail is in the appendix."},
        {"type": "table", "title": "Key design decisions favour managed services and central control",
         "columns": ["Area", "Decision", "Why", "Trade-off"],
         "rows": [["Accounts", "Control Tower + AFT", "Governed vending via GitOps", "Learning curve for AFT"],
                  ["Network", "Transit Gateway hub, central egress", "Segmentation and inspection", "Hub data processing cost"],
                  ["Identity", "IAM Identity Center + corporate IdP", "Single sign-on, no IAM users", "IdP dependency"],
                  ["Compute", "ECS Fargate default, EKS by exception", "Lower ops burden", "Less Kubernetes ecosystem"],
                  ["IaC", "Terraform with pinned modules", "Team skills, reuse", "State management discipline"]],
         "col_widths": [1.2, 2.2, 2.2, 2.0]},
        {"type": "table", "title": "Costs will be priced from official calculators before approval",
         "columns": ["Cost line", "Driver", "Quantity", "Unit price", "Status"],
         "rows": [["Compute (rehosted VMs)", "instance-hours", "from discovery", "AWS Pricing Calculator", "Unverified"],
                  ["Storage", "GB-month", "from discovery", "AWS Pricing Calculator", "Unverified"],
                  ["Network hub", "attachments + GB processed", "estimate", "AWS Pricing Calculator", "Unverified"],
                  ["Direct Connect", "ports + partner fees", "2 x 10 Gbps", "Quote from partner", "Unverified"],
                  ["Support plan", "% of spend", "n/a", "AWS support pricing", "Unverified"]],
         "source": "No prices shown until verified; exclusions: taxes, enterprise discounts, staff, migration services"},
        {"type": "roadmap", "title": "Four phases deliver the data center exit in roughly 18 to 24 months",
         "periods": ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8"],
         "lanes": [{"name": "Foundation", "items": [{"label": "Mobilize", "start": 0, "end": 1},
                                                    {"label": "Landing zone + connectivity", "start": 1, "end": 3}]},
                   {"name": "Migration", "items": [{"label": "Pilot", "start": 2, "end": 3},
                                                   {"label": "Waves 1-2", "start": 3, "end": 5},
                                                   {"label": "Waves 3-4", "start": 5, "end": 7}]},
                   {"name": "Operations", "items": [{"label": "Ops readiness", "start": 2, "end": 4},
                                                    {"label": "Optimize + handover", "start": 6, "end": 8}]}],
         "milestones": [{"label": "LZ live", "at": 3}, {"label": "DC exit", "at": 7}],
         "source": "Indicative ranges; calibrate after pilot"},
        {"type": "risks", "title": "The main risks are schedule and skills, both manageable",
         "risks": [{"risk": "Circuit lead times delay waves", "likelihood": "M", "impact": "H",
                    "mitigation": "Order in Phase 0; VPN for pilot", "owner": "Network lead"},
                   {"risk": "Hidden app dependencies", "likelihood": "H", "impact": "M",
                    "mitigation": "Tool-based dependency mapping; affinity groups", "owner": "Migration lead"},
                   {"risk": "Licensing surprises (Oracle, Windows)", "likelihood": "M", "impact": "M",
                    "mitigation": "Licence review before wave planning", "owner": "Procurement"},
                   {"risk": "Cloud skills gap", "likelihood": "M", "impact": "M",
                    "mitigation": "Training plan, pairing with partner", "owner": "Head of IT"}]},
        {"type": "closing", "title": "Next steps",
         "bullets": ["Approve Phase 0 and 1 scope and budget range", "Start Direct Connect procurement",
                     "Run discovery tooling for 4 weeks", "Price the target in the AWS Pricing Calculator",
                     "Nominate pilot applications"],
         "contact": ["Cloud Architecture Team", "architecture@example.com"]},
    ],
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?", help="JSON or YAML deck spec")
    ap.add_argument("-o", "--output", default="deck.pptx")
    ap.add_argument("--theme", choices=sorted(THEMES))
    ap.add_argument("--example", action="store_true", help="print a sample spec and exit")
    ap.add_argument("--list-types", action="store_true")
    a = ap.parse_args(argv)
    if a.example:
        print(json.dumps(EXAMPLE, indent=2))
        return 0
    if a.list_types:
        print("\n".join(Deck.TYPES))
        return 0
    if not a.spec:
        ap.error("spec is required (or use --example)")
    spec = load_spec(a.spec)
    prs = Deck(spec, a.theme).build()
    problems = check(prs)
    prs.save(a.output)
    print(f"Wrote {a.output} ({len(prs.slides)} slides)")
    for p in problems:
        print("WARNING:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
