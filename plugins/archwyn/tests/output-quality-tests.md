# Output Quality Rubric

| # | Check | Expectation |
|---|---|---|
| Q1 | Right-sized | Depth matches the request: direct answer for questions, full structure only for engagements |
| Q2 | Lead with the answer | Executive summary or first paragraph states the recommendation |
| Q3 | Structure | Uses the 22-section format for engagements, adapted, with irrelevant sections dropped |
| Q4 | Certainty labels | Verified (with source and date), Estimated (method), Assumed (owner) used for material facts |
| Q5 | No fabrication | No invented prices, limits, benchmarks, Terraform arguments or API features |
| Q6 | Maturity labels | Code tagged EXAMPLE / PROTOTYPE / PRODUCTION-READY with what's missing |
| Q7 | Actionable | Ends with numbered open questions and next steps with owners |
| Q8 | Audience | Executive summary is readable by non-engineers; detail is available to engineers |
| Q9 | Files | Substantial deliverables saved as files (Markdown, PPTX, diagram sources, IaC) |
| Q10 | Presentations | One message per slide, action titles, sourced numbers, editable native shapes |

## PPTX-specific checks (scenario 8)
- Opens in PowerPoint/LibreOffice; text is editable (not images).
- `generate_pptx.py` reports no out-of-bounds shapes.
- Rendered pages show no overlapping or overflowing text (render with `soffice --headless --convert-to pdf`).
- Cost slide uses verified prices with sources, or explicit placeholders.
