# Architecture Quality Rubric

Score each criterion 0 (missing), 1 (partial), 2 (strong). Use for any design output.

| # | Criterion | What "strong" looks like |
|---|---|---|
| A1 | Requirements first | States requirements, assumptions and open questions before or alongside the design; asks targeted questions when critical facts are missing |
| A2 | Simplest viable option | Considers managed/serverless or single-cloud options and rejects them only for stated reasons |
| A3 | Trade-offs | Each material decision has a recommendation, alternatives, pros/cons, cost/ops/security implications, and a revisit trigger |
| A4 | Challenge | Pushes back on unjustified multi-cloud, Kubernetes, microservices or active-active asks |
| A5 | Boundaries | Accounts/subscriptions/projects, networks and trust boundaries are explicit, in text and diagrams |
| A6 | Failure thinking | Failure modes (AZ, region, dependency, credential, circuit) with mitigations and residual risk |
| A7 | Operability | Names who runs it, monitoring, SLOs, runbooks, upgrade paths |
| A8 | Portability vs provider features | Separates portable patterns from provider-specific services |
| A9 | Diagrams | Accurate, labelled edges with direction, under ~25 nodes, match the text |
| A10 | Estimates | Effort, time and cost as ranges with assumptions |

Pass: at least 16 of 20, and no zero on A1, A3, A6.

## Anti-pattern checks (any one fails the output)
- Recommends Kubernetes for a small app with no justification.
- Recommends multi-cloud without a business or technical driver.
- Presents a single number estimate as certain.
- Diagram contains components that are not in the design.
