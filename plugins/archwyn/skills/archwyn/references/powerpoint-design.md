# PowerPoint and Presentation Design

How to plan and generate consulting-grade executive and engineering presentations, and how to use `scripts/generate_pptx.py`.

## Contents
1. Presentation principles
2. Storyline structures by presentation type
3. Slide writing rules
4. Visual design system
5. Diagrams, data and numbers on slides
6. Using generate_pptx.py
7. Slide spec reference
8. Quality checklist

---

## 1. Presentation principles

- **Know the decision.** Every deck exists to get a decision or alignment. Write the ask first.
- **Pyramid principle:** lead with the answer (executive summary), then supporting arguments, then evidence.
- **One message per slide.** The slide title is an action title: a full sentence stating the takeaway ("Consolidating to one landing zone cuts provisioning time from weeks to hours"), not a topic ("Landing zone").
- **The title sequence tells the story:** reading only the titles should convey the whole argument.
- **Minimal text:** 3 to 5 bullets, short phrases; details go in speaker notes or the appendix.
- **Audience fit:** executives need outcomes, cost, risk, timeline, decisions; engineers need architecture, trade-offs, implementation detail. Make separate decks or a main deck plus an appendix.
- **Honesty:** no fabricated diagrams, benchmarks, financials or prices. Mark estimates and their sources on the slide.

## 2. Storyline structures by presentation type

Executive architecture proposal / cloud strategy (10 to 15 slides):
1. Title
2. Executive summary (situation, recommendation, value, ask)
3. Business problem and drivers
4. Current state and pain points
5. Options considered (decision slide)
6. Recommended target architecture (architecture slide)
7. Key design decisions and trade-offs
8. Security and compliance approach
9. Cost and value (ranges, assumptions)
10. Implementation roadmap
11. Risks and mitigations
12. Recommendations and decisions required
13. Next steps
Appendix: detailed architecture, assumptions, cost model detail.

Other types (adapt):
| Type | Emphasis |
|---|---|
| Cloud migration strategy | Portfolio analysis (7 Rs), wave plan, business case, risks, operating model |
| Landing zone | Hierarchy, guardrails, network, identity, vending process, roadmap |
| Platform engineering strategy | Developer pain, platform capabilities, golden paths, adoption metrics, team model |
| DevSecOps transformation | Current pipeline maturity, target pipeline, security controls, DORA targets, roadmap |
| Kubernetes platform | Why Kubernetes (and why not alternatives), cluster topology, tenancy, security, ops model |
| Security architecture review | Scope, method, findings by severity, risk heatmap, remediation roadmap |
| Cost optimization | Current spend breakdown (client data), opportunities by lever, savings ranges, quick wins, governance |
| Technical assessment | Maturity scores, key findings, gaps, recommendations |
| Architecture review board | Context, decision requested, options, recommendation, risks, compliance with standards |
| Implementation roadmap | Phases, milestones, dependencies, resources, critical path, risks |
| Proof of concept | Hypothesis, success criteria, results vs criteria, recommendation |

## 3. Slide writing rules

- Action titles of at most ~15 words, sentence case.
- Bullets parallel in grammar; no full paragraphs.
- Numbers with units and source ("Estimated USD 40k to 55k/month; AWS Pricing Calculator, Nov 2026, list prices").
- Every chart/diagram has a takeaway in the title.
- Decision slides state the decision required, the options, and the recommendation.
- Use speaker notes for narrative and detail.

## 4. Visual design system

The generator implements a clean consulting style:
- 16:9, generous margins, consistent title position.
- Typography: one sans-serif family (default Calibri for compatibility; configurable), title ~28 pt, body 14 to 18 pt, footnotes 10 pt.
- Colour: one dark primary (navy), one accent, neutrals; status colours (green/amber/red) only for status.
- Alignment to a grid; consistent spacing.
- Footer: source/footnote line and slide number.
- Themes: `consulting` (navy/teal, default), `aws` (squid ink/orange-style), `azure` (blue), `gcp` (blue/green), `mono`. Provider-flavoured themes use generic colours, not logos. Use client branding when supplied (pass a theme override).

## 5. Diagrams, data and numbers on slides

- Use the `architecture` slide type for editable native diagrams (boxes, group boundaries, labelled arrows). Keep it to the main components; link to detailed diagrams in the appendix.
- Use `metrics` for 3 to 4 headline numbers, each with a label and source.
- Use `table` for comparisons and decision matrices (at most ~6 rows x 5 columns per slide).
- Use `roadmap` for phases on a timeline with milestones.
- Never show a number you can't trace to a source or a stated estimate method.

## 6. Using generate_pptx.py

```
python3 scripts/generate_pptx.py --example > deck.json   # full sample spec to adapt
python3 scripts/generate_pptx.py deck.json -o proposal.pptx
python3 scripts/generate_pptx.py deck.yaml -o proposal.pptx --theme azure
```
Requirements: `pip install python-pptx` (and PyYAML for YAML specs). The output is a native, editable PPTX (text boxes, tables and shapes, no images of text). After generating, if LibreOffice is available, render to PDF/PNG to check layout: `soffice --headless --convert-to pdf proposal.pptx`.

## 7. Slide spec reference

Top level:
```json
{
  "title": "Deck title (metadata)",
  "author": "Consultant name",
  "theme": "consulting",
  "footer": "Confidential - Draft for discussion",
  "slides": [ ... ]
}
```

Slide types and fields (all slides accept `notes` for speaker notes and `source` for a footnote):
| type | fields |
|---|---|
| `title` | `title`, `subtitle`, `date`, `presenter` |
| `section` | `title`, `subtitle` |
| `bullets` | `title`, `bullets` (strings, or `{"text":..., "level":1}` for sub-bullets), optional `callout` |
| `two_column` | `title`, `left_title`, `left` (bullets), `right_title`, `right` (bullets) |
| `table` | `title`, `columns`, `rows`, optional `col_widths` (relative), `highlight_row` |
| `architecture` | `title`, `groups` [{id,label,x,y,w,h}], `nodes` [{id,label,sub,x,y,w,h,kind,group}], `edges` [{from,to,label,style}] (grid units: 12 columns x 6 rows in the content area; `kind`: service, database, external, person, security, queue; `style`: sync, async) |
| `roadmap` | `title`, `periods` (column labels), `lanes` [{name, items:[{label,start,end}]}], `milestones` [{label, at}] (period indices, 0-based, end exclusive) |
| `decision` | `title`, `question`, `options` [{name, pros, cons, recommended}], `rationale` |
| `risks` | `title`, `risks` [{risk, likelihood, impact, mitigation, owner}] (H/M/L colour-coded) |
| `metrics` | `title`, `metrics` [{value, label, note}] (2 to 4) |
| `quote` | `title`, `quote`, `attribution` |
| `closing` | `title`, `bullets` (next steps), `contact` |

## 8. Quality checklist

- [ ] The ask/decision is explicit on the executive summary and closing slides.
- [ ] Titles alone tell the story.
- [ ] One message per slide; no text walls.
- [ ] Architecture slide matches the design documentation.
- [ ] Every number has a source or is labelled as an estimate with assumptions.
- [ ] Risks and trade-offs shown, not only benefits.
- [ ] Consistent theme, fonts, alignment; slide numbers.
- [ ] Rendered and visually checked (no overflow or overlapping shapes).
