# Test results

Run date: 2026-11-30. Skill version: 1.0.0.

## Automated tests (no model calls)

`python -m unittest discover -s tests -v`: **25 of 25 pass.**

They cover the skill structure (frontmatter, routing table, every reference and template mentioned), the PPTX generator, the diagram generator and validators (including the bad fixtures), the artifact validator (examples have 0 errors, insecure fixtures are caught), the eval case format, a no-hard-coded-price check, and plugin packaging (manifest versions match, marketplace entry points at the repo root, commands have descriptions, diagrams route to archsmith).

## Acceptance scenarios (behavioural)

Each of the 10 scenarios in `evals/` was run once with the skill loaded, by a separate model session with no web access. Output is in the run workspace, not in this repository.

| Scenario | Assertions passed | Notes |
|---|---|---|
| aws-landing-zone | 7 of 7 | 22-section design, Control Tower with AFT compared to LZA, prototype Terraform with pinned provider |
| azure-landing-zone | 6 of 6 | ALZ hierarchy, policy in audit mode first, PIM, private DNS, ExpressRoute with VPN backup |
| gcp-foundation | 5 of 5 | Environment-first folders, org policies, Shared VPC, aggregated sink, VPC-SC dry run |
| hybrid-vmware-connectivity | 6 of 6 | Two circuits per cloud, DNS both ways, IP plan, no cloud-to-cloud network on day one |
| eks-multi-team-platform | 6 of 6 | Cluster per environment class, namespace controls, Kyverno, Pod Identity, no mesh at launch |
| gitlab-devsecops-platform | 6 of 6 | Four pipelines, OIDC, cosign signing with Kyverno admission, digest promotion through Argo CD |
| datacenter-to-aws-migration | 6 of 6 | 7 Rs, discovery first, pilot wave, rollback, Oracle and SQL Server licensing flagged, ranges |
| executive-pptx-proposal | 5 of 5 | 16 slides, 19 native connectors, 0 pictures, no dollar figures; roadmap, risks and next steps present |
| finops-three-cloud-compare | 5 of 5 | No totals by design: every unit price is a marked blank, with a line-item CSV |
| architecture-review-remediation | 6 of 6 | Open SSH, static keys and same-account backups rated Critical; ECS Fargate chosen, Kubernetes rejected |

**Total: 58 of 58 assertions.**

## How these were graded, and what that does not show

- Text assertions were checked with keyword patterns over the response and its output files, then the negative ones were checked by hand: no dollar figures in any response, no `:latest` tags in the GitLab output, Kubernetes rejected in the review, cloud-to-cloud links deferred in the hybrid design, service mesh deferred in the EKS design. The deck was inspected with python-pptx.
- Keyword grading finds that a topic is covered. It cannot tell whether the advice is right. Treat 58 of 58 as "nothing required is missing", not as proof of quality. Run `claude plugin eval . --allow-tools Write,Edit,Bash` for model-graded results.
- One run per scenario, with the skill only. There is no baseline without the skill, so this does not measure how much the skill adds.
- Five of the runs were interrupted by a usage limit and resumed from their saved work. Those five (AWS, Azure, GCP, EKS, GitLab) were resumed after the repository moved to the plugin layout and followed the archsmith rule for draw.io. The other five finished before the move.
- The runs had no web access, so version pins, policy IDs and provider arguments in the generated code are marked "verify" and were not checked against official sources.
- `terraform validate`, `tflint`, `checkov`, `kubeconform`, `conftest`, a Bicep compiler and GitLab CI Lint were not available. Only the bundled static validators ran: 0 errors across the run outputs. Their warnings were `<SHA>` placeholders on purpose, plus a few known false positives (module provider aliases, a pipeline template that gets its OIDC token elsewhere).
- Token use and timing were not recorded consistently, so there are no benchmark numbers.

## Known gaps found

- The bundled draw.io output is a simple grid layout and is now only a fallback; draw.io work goes through the archsmith skill, which was not installed in the test runs.
- The static validators are heuristic and a first gate only; run the real toolchain in CI.
