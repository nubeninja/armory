# Platform Engineering

Internal developer platforms (IDP), platform as a product, golden paths, self-service, Backstage, Crossplane, Karpenter, multi-tenancy, developer experience and platform observability.

## Contents
1. When to build a platform
2. Platform as a product
3. Reference architecture of an IDP
4. Golden paths
5. Self-service and service catalogs
6. Tooling options
7. Multi-tenancy models
8. Cluster and environment lifecycle
9. Platform observability and metrics
10. Team topology and operating model
11. Platform roadmap template

---

## 1. When to build a platform

A platform is worth it when many teams repeat the same undifferentiated work (environments, pipelines, observability, security controls) and cognitive load slows delivery. Signals: 5+ product teams, inconsistent deployments, long environment lead times, security findings repeated across teams.

Not worth it (yet) when: one or two teams, a small number of services, or when managed PaaS (Cloud Run, Container Apps, App Service, ECS Fargate, Heroku-style services) already covers the needs. The cheapest platform is a curated set of managed services plus templates. Start with a "thinnest viable platform" (CNCF Platforms white paper / Team Topologies term) and grow based on demand.

## 2. Platform as a product

- Product manager for the platform; users are developers.
- Discover pain points (developer surveys, interviews, value stream mapping); prioritize by impact.
- Voluntary adoption is the test: if teams must be forced, the platform is not good enough yet (mandate only security/compliance guardrails).
- Publish a roadmap, SLAs/SLOs for platform services, documentation, and support channels.
- Measure outcomes (section 9), not features shipped.

## 3. Reference architecture of an IDP

Layers (adapted from the CNCF Platforms white paper and common reference models):

| Plane | Purpose | Example components |
|---|---|---|
| Developer control plane | Portal, CLI, templates, docs, scorecards | Backstage (or commercial portals such as Port, Cortex), service templates, TechDocs |
| Integration and delivery plane | CI, CD, registries, GitOps, secrets, policy | GitHub Actions/GitLab CI, Argo CD/Flux, Artifact registries, Vault/ESO, OPA/Kyverno |
| Resource plane | Compute, data, networking provisioned via APIs | Kubernetes clusters (EKS/AKS/GKE/OpenShift), Crossplane or Terraform modules, managed databases, queues |
| Monitoring and logging plane | Observability for apps and the platform | OpenTelemetry, Prometheus, Grafana, Loki/Tempo, Datadog, cloud-native monitoring |
| Security plane | Identity, policy, scanning, runtime protection | IdP/OIDC, workload identity, admission control, image signing, CSPM |

Platform orchestrators (for example Humanitec, Kratix, Score spec) can sit between the developer plane and resource plane to translate abstract workload specs into environment-specific resources; adopt only if the abstraction is wanted.

## 4. Golden paths

A golden path is a supported, opinionated, end-to-end route for a common task (for example "new Java REST service on Kubernetes with Postgres"). It includes:
- Template repo (code skeleton, Dockerfile, Helm chart/Kustomize, pipeline, tests).
- Pre-wired observability (OTel SDK, dashboards, alerts, SLO templates).
- Security baked in (scanning, signing, policies, secrets integration).
- Infrastructure request (database, queue, bucket) through self-service.
- Documentation and ownership metadata (catalog entry).
Golden paths are paved, not walled: teams can leave the path, but then own the extra work and still meet guardrails.

## 5. Self-service and service catalogs

- **Catalog:** every service, API, resource, team and owner with metadata (Backstage software catalog `catalog-info.yaml`). Scorecards for production readiness (owner, on-call, SLOs, runbook, dependency versions).
- **Self-service actions:** create service from template, create environment, request database, rotate secret, get temporary access.
- Back self-service with code: templates generate PRs to Git; GitOps/IaC applies them with policy checks. Avoid portals that click-provision outside of Git.

## 6. Tooling options

| Need | Options | Notes |
|---|---|---|
| Portal | Backstage (CNCF incubating, open source), commercial portals | Backstage needs engineering investment (plugins, upgrades); managed Backstage offerings exist |
| Infra composition via Kubernetes APIs | **Crossplane** (CNCF), AWS Controllers for Kubernetes (ACK), Azure Service Operator, Config Connector (GCP) | Crossplane compositions/XRDs define platform APIs (for example `PostgreSQLInstance`) with provider-agnostic claims; requires Kubernetes control plane operations |
| Infra via Terraform | Terraform modules + automation (Atlantis, HCP Terraform, Spacelift, env0) | Mature; easier for infra teams already on Terraform |
| Node autoscaling | **Karpenter** (AWS-originated, now also on Azure via AKS Node Auto Provisioning), Cluster Autoscaler | Karpenter provisions right-sized nodes per pending pods; NodePools/EC2NodeClass; consolidation for cost |
| Managed node automation | EKS Auto Mode, GKE Autopilot, AKS Automatic | Less control, much less toil |
| Event autoscaling | KEDA | Scale on queue depth, events |
| Policy | Kyverno, OPA Gatekeeper | |
| Secrets | External Secrets Operator, Vault/OpenBao | |
| Multi-cluster | Argo CD ApplicationSets, Flux, Cluster API, Rancher, OpenShift ACM, GKE fleets | |

## 7. Multi-tenancy models

| Model | Isolation | Cost | Ops | Fit |
|---|---|---|---|---|
| Namespace per team in shared clusters | Soft (RBAC, NetworkPolicy, quotas, Pod Security) | Lowest | Lowest cluster count | Trusted internal teams, same compliance level |
| Virtual clusters (vCluster) | Medium (separate control plane, shared nodes) | Low-medium | Medium | Teams needing cluster-admin-like control |
| Dedicated node pools per tenant in shared cluster | Medium (node isolation via taints/affinity) | Medium | Medium | Noisy-neighbour or compliance-sensitive workloads |
| Cluster per team/env | Hard | Higher | High (needs fleet automation) | Strong isolation, regulatory scope separation, different upgrade cadences |
| Account/subscription/project per tenant + cluster | Hardest | Highest | Highest | Regulated, external customers |

Common recommendation: separate clusters per environment class (prod vs non-prod) and per compliance scope; namespaces per team inside them; dedicated node pools for special needs. Hierarchical namespaces or tenancy operators (Capsule) help at scale.

Tenant controls checklist: namespace-scoped RBAC bound to IdP groups, ResourceQuota and LimitRange, default-deny NetworkPolicy, Pod Security Admission `restricted` (or policy engine equivalent), workload identity per service account, cost allocation labels, per-tenant ingress/gateway rules.

## 8. Cluster and environment lifecycle

- Clusters are cattle: created by IaC (Terraform modules, Cluster API, eksctl config in Git), bootstrapped by GitOps (add-ons via Argo CD/Flux).
- Version policy: stay within supported Kubernetes versions; upgrade cadence aligned with the provider's support window (each provider publishes a calendar; check current versions); test upgrades in non-prod clusters first; blue/green cluster upgrades for high-risk jumps.
- Add-on lifecycle: CNI, CoreDNS, kube-proxy, CSI drivers, ingress/gateway, cert-manager, external-dns, observability agents, policy engine; versions tracked and upgraded together.
- Ephemeral environments: per-PR preview environments (namespaces or vClusters) with TTL.

## 9. Platform observability and metrics

- Platform SLOs: cluster API availability, deployment pipeline success rate and duration, time to provision an environment, golden-path template success rate.
- Developer outcomes: DORA metrics by team, onboarding time to first deploy, time to create a new service, developer satisfaction (survey, for example quarterly), cognitive-load measures (SPACE framework).
- Adoption: % services on golden paths, active portal users, self-service actions per week.
- Cost: cost per tenant/namespace (OpenCost/Kubecost, cloud cost allocation), idle capacity.

## 10. Team topology and operating model

- Team Topologies: stream-aligned teams (product), platform team (provides X-as-a-service), enabling teams (coach), complicated-subsystem teams.
- Platform team size grows with demand; start small (for example a handful of engineers) and avoid building everything at once.
- Clear responsibility split (RACI): platform owns clusters, add-ons, templates, pipelines; product teams own their services, SLOs, and on-call for their services.
- Support model: documentation first, office hours, a support channel, an incident process including the platform.

## 11. Platform roadmap template

| Phase | Duration (range) | Outcomes |
|---|---|---|
| 0. Discover | 2 to 6 weeks | Developer pain points, current-state value stream, platform vision, success metrics |
| 1. Thinnest viable platform | 1 to 3 months | One golden path end to end for one or two pilot teams; IaC'd clusters; GitOps; basic observability |
| 2. Expand | 3 to 6 months | More golden paths, self-service resources, portal/catalog, policy guardrails, cost visibility |
| 3. Scale | 6 to 12 months | Multi-cluster/region, scorecards, ephemeral environments, platform SLOs, broad adoption |
| 4. Optimize | Ongoing | Cost optimization, DX improvements driven by metrics |
Durations are indicative ranges and depend on team size and starting maturity.
