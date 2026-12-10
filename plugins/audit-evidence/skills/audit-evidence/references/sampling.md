# Populations and sampling

Auditors test a sample from a complete population. Give them the full population first and let them choose the sample when they want to; if the user asks you to pre-select, use the sizes below and record how the sample was drawn.

## Typical sample sizes by control frequency

These are common starting points in SOC 2 and ISO audits, not a rule. Confirm with the auditor.

| Control frequency | Typical sample |
|---|---|
| Annual | 1 |
| Quarterly | 2 |
| Monthly | 2 to 5 |
| Weekly | 5 to 15 |
| Daily | 20 to 40 |
| Many times a day (for example code changes) | 25 to 60 |

## Drawing a sample

1. Export the full population with a stable ID per item (PR number, ticket key, user ID).
2. Draw randomly with a recorded seed, for example `python3 -c "import random; random.seed(20260702); print(sorted(random.sample(ids, 25)))"`, and store the seed and the population file hash in `INDEX.md`.
3. Collect the evidence for each sampled item (for a PR: the reviews, CI checks and merge record).
4. Report every exception found in the sample; never replace a failing item with another one.
