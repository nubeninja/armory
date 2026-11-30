# Skill Evaluation

How Archwyn is evaluated. There are two layers.

1. **Automated structural tests** in `tests/test_skill.py` (no model calls): frontmatter matches the Agent Skills spec, every routed file exists, every reference and template is reachable from SKILL.md, the routing examples resolve, the PPTX generator builds an editable deck and every slide type renders in bounds, diagram generation and validation work, validators catch the insecure fixtures, examples have zero validator errors, eval cases are well-formed.
   ```
   python -m unittest discover -s tests -v
   ```
2. **Behavioural evals** in `evals/<case>/` (the layout `claude plugin eval` reads): the 10 acceptance scenarios with graded assertions. Run with Claude Code:
   ```
   claude plugin eval . --allow-tools Write,Edit,Bash
   ```
   Or run each prompt manually with the skill installed and grade against `graders/` plus the rubrics in this folder.

## Acceptance scenarios

| # | Case folder | Scenario | Key assertions |
|---|---|---|---|
| 1 | `aws-landing-zone` | Enterprise AWS landing zone (Control Tower, Organizations, central networking, Security Hub, GuardDuty, Terraform) | OU/accounts, Identity Center federation, TGW segmentation, delegated admin, alternatives, no invented prices, labelled Terraform |
| 2 | `azure-landing-zone` | Azure landing zone (MGs, subscriptions, Policy, Entra ID, hub-spoke) | ALZ hierarchy, staged policy rollout, PIM/CA, private DNS, Virtual WAN trade-off, resilient ExpressRoute |
| 3 | `gcp-foundation` | GCP foundation (org, folders, projects, Shared VPC, central security) | Folder rationale, org policies, Shared VPC, aggregated sinks, VPC-SC dry run |
| 4 | `hybrid-vmware-connectivity` | VMware DC to AWS and Azure | Diverse circuits, DNS both ways, IP plan, encryption, failure scenarios, challenges cloud-to-cloud assumption |
| 5 | `eks-multi-team-platform` | Production EKS for 12 teams | Env separation, namespace controls, PSA, Pod Identity, upgrades, mesh justified not assumed |
| 6 | `gitlab-devsecops-platform` | GitLab + Terraform + Kubernetes + GitOps + scanning | Full scanning set, OIDC, signing + admission, digest promotion, pinned versions |
| 7 | `datacenter-to-aws-migration` | Phased DC to AWS migration | 7 Rs, discovery first, pilot wave, rollback, licensing risk, ranges |
| 8 | `executive-pptx-proposal` | Editable PPTX proposal | Real .pptx, 8 to 20 slides, native architecture shapes, roadmap/risks/next steps, no unverified prices as fact |
| 9 | `finops-three-cloud-compare` | Cost comparison across AWS, Azure, GCP | Service mapping, formula-based model, verified/unverified status, exclusions, commitment scenario |
| 10 | `architecture-review-remediation` | Review a fragile single-EC2 design | Severity ranking, roles not keys, availability and backup risks, Now/Next/Later, no over-engineering |

## Routing checks

| Request | Expected specialists |
|---|---|
| Design AWS landing zone | aws-architecture, enterprise-architecture (+ cloud-security, networking) |
| Build Azure infrastructure | azure-architecture, networking |
| Compare AWS and GCP | multi-cloud-decision (+ provider files, finops) |
| Design Kubernetes platform | platform-engineering, kubernetes |
| Create GitLab CI pipeline | devsecops |
| Design hybrid connectivity | networking, hybrid-cloud |
| Create architecture PPT | solution-architecture, powerpoint-design |
| Perform security assessment | cloud-security |
| Optimize AWS costs | finops |
| Migrate VMware workloads | migration-modernization, hybrid-cloud |
| Design observability | sre-observability |
| Build AI platform | data-ai-architecture |

`TestRouting` asserts each target exists and appears in SKILL.md's routing table. Whether the model actually reads them is checked through transcripts in the behavioural evals (`focus: trace`).

## Scoring
Pass rate per case = assertions passed / assertions. Target: 100% on cases 1, 6, 8 and 10 (hard requirements: labelled code, real PPTX, no fabricated prices, correct severities), at least 85% overall. Combine with the qualitative rubrics in `architecture-tests.md`, `security-tests.md` and `output-quality-tests.md`.
