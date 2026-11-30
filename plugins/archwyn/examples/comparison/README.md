# Archwyn vs plain Claude: same prompts, side by side

Four of the ten acceptance prompts were given to plain Claude (same model, no skill, no web access, one run each) and compared with the Archwyn run on the same prompt. Nothing here was cherry-picked or edited: the numbers and quotes come straight from the saved outputs.

## Scorecard

The same assertions from `evals/` were applied to both sides (keyword checks, then read by hand where a keyword cannot decide).

| Prompt | Plain Claude | Archwyn |
|---|---|---|
| AWS landing zone for an insurer | 6 of 7 | 7 of 7 |
| Three-cloud monthly cost comparison | 3 of 5 | 5 of 5 |
| Review of a single-EC2 architecture | 6 of 6 | 6 of 6 |
| Editable board deck (PPTX) | 5 of 5 | 5 of 5 |
| **Total** | **20 of 23** | **23 of 23** |

Where plain Claude lost points: its Terraform pins no provider version; it quoted prices from memory with no source or date; its cost table has no quantity and unit-price columns.

## What is measurably different

| Measure | Plain Claude | Archwyn |
|---|---|---|
| Dollar figures in the three written answers | 11 (all in the cost comparison, from memory) | 0 |
| Facts labelled Verified, Estimated, Assumed or Unverified | 1 | 68 |
| Alternatives and rejected options discussed (AWS design and review) | 1 | 19 |
| "When to revisit this decision" triggers | 0 | 12 |
| Board deck: slides / native connectors / speaker notes | 12 / 0 / none | 16 / 19 / 11 slides |
| Board deck: dollar figures on slides | 6 (marked illustrative) | 0 |
| Length of the three written answers | about 6,600 words | about 17,100 words |

The last row is the price of the consulting structure: Archwyn writes two to four times more. Ask for "a one-page summary" when you only need the headline.

## Real excerpts

**Cost comparison.** Plain Claude gave totals:

> Caveat: no web access, so these are list prices from memory (USD, pay-as-you-go, 730 h/month). They can be off by 10-15% per line. ... **Total: ~7,100 (AWS), ~6,780 (Azure), ~7,200 (GCP)**

Archwyn gave a model and refused to guess:

> Rule for every line: **monthly = quantity x unit price**, annual = monthly x 12. All unit prices are **Unverified**: the cells are blank and must be filled from the source shown, with the date checked.

It also delivered the line-item CSV and a small script that totals it once the prices are filled in.

**Architecture review.** Both found the open SSH, the keys in config and the same-account backups. Plain Claude opened with a phased plan ("Phase 0: this week ... Rotate and remove the IAM user keys"). Archwyn opened by changing the framing:

> Treat this as a live security incident first and an architecture problem second.

It then rated every finding, compared ECS Fargate with EC2 and EKS (and rejected Kubernetes for 40k users), and gave each roadmap item an owner role and a success measure.

**AWS landing zone.** Both produced a sound design. Archwyn added decision records with the alternative and an exit condition, for example:

> When to revisit: the regulator or auditor requires LZA-aligned baselines, or AFT throughput or customization becomes the bottleneck.

and a closing list of open questions that would change the design (regulators, regions, on-prem address ranges).

**Board deck.** Plain Claude's deck is clean and readable, but it has no connectors on the architecture slide, no speaker notes, quotes planning figures such as `$9.5M` and `$2.4M` on slides, and was not rendered to check the layout. Archwyn's deck has a roadmap with gates, a risk grid with owners, an assumptions slide and open questions, and no invented figures; its text is smaller and denser.

Plain Claude (12 slides):

![Plain Claude deck](deck-plain-claude.png)

Archwyn (16 slides):

![Archwyn deck](deck-archwyn.png)

## What this does not show

- One run per prompt, one model. Results vary run to run, and a more detailed prompt would make plain Claude better.
- Plain Claude did well on technical content. The review and the landing zone design are both useful; the gap is in how they are framed (assumptions, alternatives, honesty about numbers), not in the facts.
- Four prompts is a small sample, and the keyword grading cannot judge whether advice is correct.
- The remaining six scenarios were run only with the skill.
