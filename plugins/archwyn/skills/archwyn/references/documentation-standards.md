# Documentation Standards

How to write consulting deliverables for technical and non-technical audiences: structure, style, versioning, and which template to use.

## Contents
1. Deliverable catalogue
2. Writing style
3. Executive summary formula
4. Document control
5. Diagrams and tables in documents
6. Runbooks and operational docs
7. Labelling certainty and maturity
8. Review checklist

---

## 1. Deliverable catalogue

| Deliverable | Audience | Template / source |
|---|---|---|
| Executive summary | Executives, sponsors | Section 3 below; first section of `templates/architecture-document.md` |
| Architecture document (full engagement) | All | `templates/architecture-document.md` (22 sections) |
| High-level design (HLD) | Architects, leads | `templates/hld-template.md` |
| Low-level design (LLD) | Engineers | `templates/lld-template.md` |
| Architecture decision record | Architects, future maintainers | `templates/adr-template.md` |
| Current-state / security assessment | Sponsors, architects | `templates/assessment-template.md` |
| Migration plan | Program team | `templates/migration-plan.md` |
| Risk, assumption, issue, dependency registers | PM, sponsors | `templates/risk-register.md` |
| Implementation roadmap | Sponsors, PM | `templates/implementation-roadmap.md` |
| Executive presentation | Executives | `templates/executive-presentation.md` + `scripts/generate_pptx.py` |
| Infrastructure design | Engineers | LLD sections on network, compute, storage |
| Security design | Security, auditors | HLD/LLD security sections + threat model (`cloud-security.md`) |
| Deployment guide | Engineers | Section 6 |
| Operations guide and runbooks | Ops/SRE | Section 6 |
| DR and BCP plan | Ops, risk | `sre-observability.md` DR section; HLD HA/DR section |
| Troubleshooting guide | Ops/support | Section 6 |
| Cost estimate | Finance, sponsors | `finops.md` cost model template |

## 2. Writing style

- Lead with the conclusion; supporting detail follows.
- Short sentences, active voice, defined terms; spell out acronyms on first use.
- Specific and measurable ("RPO 15 minutes", not "minimal data loss").
- Tables for structured comparisons; diagrams for structure and flow; prose for reasoning.
- Each section answers a question the reader has; delete sections that don't apply (say "Not in scope" rather than padding).
- Consistent naming of components across text, diagrams and code.
- Cite sources for facts that could be disputed or that change (pricing, limits, service capabilities), with access dates.

## 3. Executive summary formula

One page or less:
1. **Situation:** the business context in 2 to 3 sentences.
2. **Complication:** the problem or opportunity and why now.
3. **Recommendation:** what we recommend, in one sentence, then 3 supporting points.
4. **Value:** expected outcomes (with ranges and confidence).
5. **Cost and timeline:** ranges with key assumptions.
6. **Risks:** top 3 and mitigations.
7. **Decisions required:** numbered, with owners and dates.

## 4. Document control

Every formal document starts with:

| Field | Value |
|---|---|
| Title | |
| Version | 0.1 (draft) / 1.0 (approved) |
| Status | Draft / In review / Approved / Superseded |
| Author(s) | |
| Reviewers / approvers | |
| Date | |
| Classification | Internal / Confidential |

Plus a change log table (version, date, author, summary). Store documents in version control or a document system with history; link ADRs and diagrams by relative path or URL.

## 5. Diagrams and tables in documents

- Embed diagram source (Mermaid/PlantUML) in the document or link to the source file; keep a rendered image for readers without renderers.
- Caption each figure and table with a number and title; reference them in text.
- Tables: header row, units in headers, no merged cells in Markdown.

## 6. Runbooks and operational docs

Runbook template:
```
# Runbook: <task or alert name>
Purpose / when to use:
Severity / impact:
Prerequisites (access, tools):
Detection (alert, dashboard link):
Diagnosis steps (numbered, with commands and expected output):
Remediation steps (numbered; mark destructive steps clearly and require confirmation):
Verification:
Rollback:
Escalation (who, when):
Related: (dashboards, ADRs, postmortems)
Last tested: <date> by <name>
```

Deployment guide: prerequisites, repository layout, configuration inputs, step-by-step deployment per environment, verification, rollback, known issues.

Operations guide: service overview, architecture summary, SLOs, monitoring and alerts, routine tasks (patching, certificate rotation, backup verification, access reviews, cost reviews), runbook index, contacts and escalation, change process.

Troubleshooting guide: symptom → likely causes → checks → fixes, organised by component.

## 7. Labelling certainty and maturity

- Facts: **Verified** (source, date), **Estimated** (method), **Assumed** (owner to confirm).
- Code and configs: `EXAMPLE` (illustrative, not complete), `PROTOTYPE` (works for a PoC; gaps listed), `PRODUCTION-READY` (meets the artifact quality bar in SKILL.md section 6, tested, documented).
- Designs: Draft / Proposed / Approved.

## 8. Review checklist

- [ ] Document control and change log present.
- [ ] Executive summary readable standalone.
- [ ] Requirements traceable to design decisions.
- [ ] Assumptions, constraints, risks and open questions explicit.
- [ ] Diagrams consistent with text and code.
- [ ] Numbers sourced or labelled.
- [ ] No sections padded with generic content.
- [ ] Spell-check and consistent terminology.
