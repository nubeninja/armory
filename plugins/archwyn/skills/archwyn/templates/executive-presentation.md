# Executive Presentation Outline: <Topic>

Use this outline to plan the storyline, then convert it to a JSON spec for `scripts/generate_pptx.py`. Write action titles (full-sentence takeaways). Titles alone should tell the story.

| # | Slide type | Action title (takeaway) | Content | Source / evidence |
|---|---|---|---|---|
| 1 | title | <Proposal name> | Subtitle, client, date, presenter | |
| 2 | bullets / metrics | <Recommendation in one sentence> | Situation, recommendation, value (ranges), ask | |
| 3 | bullets | <Why act now> | Business drivers, risks of status quo | Client data |
| 4 | architecture / bullets | <What limits us today> | Current state and pain points | Assessment |
| 5 | decision | <Option X best balances ...> | Options with pros/cons, recommendation | Decision matrix |
| 6 | architecture | <Target architecture delivers ...> | Main components, boundaries, flows | HLD |
| 7 | table | <Key design decisions and trade-offs> | Decision, choice, why, trade-off | ADRs |
| 8 | bullets | <Security built in by design> | Identity, data, network, detection, compliance | Security design |
| 9 | metrics / table | <Estimated cost and value> | Monthly/annual ranges, price status, exclusions | Cost model |
| 10 | roadmap | <Delivery in N phases over X to Y months> | Phases, milestones | Roadmap |
| 11 | risks | <Key risks are manageable> | Top 4 to 6 risks, mitigations, owners | RAID |
| 12 | bullets | <We recommend ...> | Numbered recommendations, decisions required | |
| 13 | closing | <Next steps> | Actions, owners, dates | |
| A1+ | any | Appendix | Detailed architecture, assumptions, cost detail | |

## Checklist before generating
- [ ] The decision requested is explicit (slides 2 and 12).
- [ ] Every number has a source or is labelled as an estimate.
- [ ] Architecture slide matches the HLD.
- [ ] Risks and trade-offs are shown.
- [ ] 10 to 15 main slides; detail in appendix.

## Converting to a spec
Run `python3 scripts/generate_pptx.py --example` to see the JSON structure and adapt it slide by slide.
