# FinOps and Cloud Economics

Cost estimation, cost optimization, allocation and tagging, showback/chargeback, commitments, Spot, rightsizing, Kubernetes cost, unit economics, TCO, ROI and business cases.

## Contents
1. Golden rules for cost work
2. Pricing data sources
3. Cost model structure
4. Estimation workflow
5. Cost model template
6. Cross-provider comparison method
7. TCO and migration business cases
8. ROI and payback
9. Optimization levers
10. Commitments: Reserved Instances, Savings Plans, CUDs
11. Allocation, tagging, showback and chargeback
12. Kubernetes cost management
13. Unit economics
14. FinOps operating model

---

## 1. Golden rules for cost work

1. **Never invent exact prices.** Prices vary by region, tier, date, currency, and negotiated discounts, and they change. Use official sources (section 2) and record the source and date for every unit price.
2. Label every number: **Verified** (official source, date), **Estimated** (method shown), **Assumed** (client to confirm), **Excluded** (listed explicitly).
3. Show the formula (`quantity x unit price x hours`) so the client can update it.
4. Give ranges where usage is uncertain (low/expected/high scenarios).
5. Monthly and annual views; on-demand vs committed scenarios.
6. Always list exclusions: taxes, support plans, enterprise discounts, data transfer not modelled, licensing, staff, migration one-offs, third-party tools.
7. If you cannot access current prices, deliver the model with unit price placeholders and links to the official calculators, and say so.

## 2. Pricing data sources (official)

| Provider | Calculator | Programmatic |
|---|---|---|
| AWS | AWS Pricing Calculator (calculator.aws) | AWS Price List API (Query API and bulk files) |
| Azure | Azure Pricing Calculator (azure.microsoft.com/pricing/calculator) | Azure Retail Prices API (prices.azure.com) |
| Google Cloud | Google Cloud Pricing Calculator (cloud.google.com/products/calculator) | Cloud Billing Catalog API |

Also: provider product pricing pages; enterprise agreements (negotiated rates override list prices); marketplace listings for third-party software; vendor quotes for licences (Microsoft, Oracle, Red Hat, VMware, observability tools).

When web access is available, fetch prices from these sources at the time of the request and cite the page and date. If the user supplies prices or bills, use those and label them "client-provided".

## 3. Cost model structure

Categories:
- **Compute:** instances/vCPU-hours, containers, functions (requests + duration), Kubernetes control plane fees.
- **Storage:** GB-month by class, IOPS/throughput provisioned, snapshots/backups, requests/operations.
- **Database:** instance hours or capacity units, storage, I/O, backups, replicas, HA multipliers.
- **Network:** internet egress, inter-region, inter-AZ, NAT processing, transit hub attachments and data processing, load balancer hours and capacity units, private endpoints, dedicated circuits (port + partner fees), CDN.
- **Security and management:** threat detection, posture management, WAF, firewall, KMS keys and requests, secrets, logging ingestion and retention, monitoring metrics.
- **Licensing:** OS (Windows, RHEL), databases (SQL Server, Oracle), BYOL vs licence-included, third-party software.
- **Support:** provider support plans (often a percentage of spend with minimums; verify current terms).
- **Operational (people):** platform/ops FTEs, MSP fees, training.
- **Migration (one-off):** discovery, tooling, dual running, consulting, data transfer, testing, decommissioning.

## 4. Estimation workflow

1. Define the workload in provider-neutral terms: vCPU, memory, storage GB and IOPS, data transfer GB/month by path, requests/month, HA/DR topology, hours of operation, growth.
2. Map to services per provider (`multi-cloud-decision.md` equivalence table) with sizing rationale.
3. Get unit prices for the chosen region from official sources; note date.
4. Compute monthly costs per line; add HA/DR multipliers; add environments (prod, staging, dev often at reduced scale or hours).
5. Apply scenarios: on-demand; 1-year commitments; 3-year commitments; Spot where suitable.
6. Add non-infrastructure costs (support, licences, people) when doing TCO.
7. Sensitivity: identify the 3 lines that dominate cost and the assumptions they depend on.
8. Present with exclusions and confidence level.

## 5. Cost model template

| # | Category | Service | Region | Quantity driver | Quantity | Unit | Unit price | Price status | Source + date | Monthly | Annual | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Compute | <service/size> | <region> | instance-hours | 3 x 730 | hour | <fill> | Unverified | <link> | =Q x P | x12 | 3 AZs |
| 2 | Database | ... | | | | | | | | | | |
| 3 | Network | Internet egress | | GB/month | 2,000 | GB | <fill, tiered> | | | | | tiered pricing |
| ... | | | | | | | | | | | | |
| | **Total** | | | | | | | | | **sum** | **sum** | |

Assumptions block: hours/month (730 is a common convention), utilization, growth, currency, discounts excluded, environments included.
Exclusions block: list.

## 6. Cross-provider comparison method

- Use the same workload definition and region proximity for each provider.
- Compare like-for-like service tiers (HA, SLA, performance class); note where equivalence is imperfect.
- Show on-demand and committed scenarios separately; discount mechanisms differ (AWS Savings Plans/RIs, Azure Reservations/Savings Plan for compute and Hybrid Benefit, GCP committed use discounts and sustained use discounts; verify current programs).
- Include data transfer and managed service fees that differ structurally (control plane fees, NAT/transit processing).
- Present results as ranges and state the conclusion's sensitivity ("Provider A is lower in this model by roughly X to Y%, driven mainly by licensing; the result reverses if Azure Hybrid Benefit applies").
- If you could not verify prices, present the structural comparison and the formula with blanks, and recommend running the official calculators; do not guess percentages.

## 7. TCO and migration business cases

TCO compares the full cost of options over a period (typically 3 to 5 years):

| Cost element | On-prem (current) | Cloud (target) |
|---|---|---|
| Hardware (servers, storage, network) depreciation/refresh | | n/a |
| Data center (space, power, cooling) or colo fees | | n/a |
| Software licences and support | | (licence-included or BYOL) |
| Cloud consumption | n/a | |
| Network (WAN, internet, circuits) | | |
| Operations staff | | (may change, not always decrease) |
| Security and compliance tooling | | |
| Migration one-off costs | n/a | |
| Dual-running period | | |
| Exit/decommission costs | | |
| Risk-adjusted costs (outages, compliance) | | |

Business case also covers benefits that are harder to quantify: agility (time to market), resilience, avoided refresh, security improvements, talent. Separate hard savings from soft benefits. Use client data for on-prem costs; mark industry heuristics as assumptions.

## 8. ROI and payback

- ROI = (total benefits − total costs) / total costs over the period.
- Payback period = time until cumulative net benefit turns positive.
- NPV with the client's discount rate when the CFO expects it.
Present as a table by year with cumulative lines, and state the assumptions that drive the result.

## 9. Optimization levers

| Lever | Typical actions | Notes |
|---|---|---|
| Eliminate waste | Delete idle resources, unattached volumes, old snapshots, unused IPs, orphaned load balancers | Quick wins; automate detection; **confirm with owners before deleting** |
| Rightsize | Use Compute Optimizer, Azure Advisor, GCP recommenders; downsize over-provisioned instances and databases | Validate with performance data |
| Schedule | Stop non-prod outside working hours | Large share of non-prod hours are idle |
| Modernize | Arm-based instances, newer generations, serverless, managed services | Test compatibility |
| Storage tiering | Lifecycle policies, intelligent tiering, archive | Watch retrieval costs and minimum durations |
| Commitments | Savings Plans/RIs/CUDs for steady baseline | Section 10 |
| Spot/preemptible | Fault-tolerant workloads, CI runners, batch, Kubernetes stateless pools | Interruption handling required |
| Data transfer | Keep traffic in-AZ where safe, use private endpoints and gateway endpoints, CDN caching, compress, avoid unnecessary cross-region | Model before redesign |
| Logging/monitoring | Reduce noisy logs, sampling, retention tiers, table plans | Often a hidden large line |
| Licensing | BYOL, Hybrid Benefit, licence-optimized instance types, move off commercial DBs where feasible | Verify licence terms |
| Architecture | Caching, async processing, autoscaling, right data store | |

Prioritize by savings potential x ease; present as a roadmap (quick wins, medium, structural).

## 10. Commitments

- Commit only to the steady-state baseline (for example the lowest consistent usage over recent months), after rightsizing.
- Flexibility vs discount: compute-wide savings plans are flexible; instance-specific reservations give deeper discounts with less flexibility (verify current program terms per provider).
- Term: 1-year for uncertain or changing estates; 3-year for stable baselines.
- Payment options affect effective discount.
- Manage centrally (in the management/billing account) with sharing across accounts; track coverage and utilization KPIs.

## 11. Allocation, tagging, showback and chargeback

- Mandatory tags/labels: `cost-center`, `owner`, `application`, `environment`, `business-unit`; optional `project`, `data-classification`.
- Enforce at creation (tag policies, Azure Policy, GCP org policy custom constraints/label requirements via IaC checks); report compliance.
- Account/subscription/project per app/env makes allocation simpler than tags alone.
- Shared costs (network hub, security tooling, support): allocate proportionally (by spend, usage, or fixed split) and document the rule.
- Showback first (visibility), chargeback once allocation is trusted.
- Tooling: AWS Cost Explorer, CUR 2.0/Data Exports, Cost Categories; Azure Cost Management + exports; GCP billing export to BigQuery; FOCUS (FinOps Open Cost and Usage Specification) normalizes billing data across providers; third-party platforms.

## 12. Kubernetes cost management

- Allocation by namespace/label using OpenCost or Kubecost, or provider-native split cost allocation.
- Rightsize requests (VPA recommendations), bin-pack (Karpenter consolidation), Spot node pools, scale-to-zero for dev (KEDA), cluster count discipline, idle cost reporting.
- Charge shared cluster overhead (system pods, idle capacity) using a documented rule.

## 13. Unit economics

Cost per business unit (per customer, per transaction, per order, per stream hour, per model inference). Steps: pick the unit that matches the business model, allocate costs to the product, divide by volume, track trend. Use to guide architecture decisions and pricing. Show both absolute cost and unit cost; rising absolute cost with falling unit cost is often healthy growth.

## 14. FinOps operating model

FinOps Foundation framework: phases Inform, Optimize, Operate; principles include teams collaborating, business value driving decisions, everyone taking ownership, accessible and timely data, a centralized enabling team, and taking advantage of the variable cost model (check current framework wording). Capabilities include allocation, forecasting, budgeting, anomaly management, rate and usage optimization, and FinOps for AI and SaaS. Set up: FinOps lead, monthly cost reviews with engineering and finance, budgets and anomaly alerts per account/team, KPIs (allocation coverage %, commitment coverage/utilization, waste %, unit cost trend, forecast accuracy).
