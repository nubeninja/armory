# Example engagement: Production EKS platform for multiple teams

> Acceptance scenario 5: *"Design a production-grade EKS platform supporting multiple teams and isolated environments."* Fictional client; no prices quoted.

## First, should it be Kubernetes?
The client has 14 product teams, ~120 services, an existing platform team of 6 and Helm/Kubernetes skills, and needs portable workloads for an on-prem edge footprint. Those are the conditions under which Kubernetes pays for itself. **If the brief had been 3 teams and 15 HTTP services, we would recommend ECS on Fargate instead** (see `references/kubernetes.md` section 1).

## Recommendation
**Separate EKS clusters per environment class (prod, non-prod) in dedicated platform accounts, namespaces per team with restricted Pod Security, default-deny NetworkPolicies, quotas and IdP-mapped RBAC; Karpenter for nodes, Gateway API for ingress, Argo CD for GitOps, Kyverno for admission policy, EKS Pod Identity for AWS access, and managed Prometheus/Grafana with OpenTelemetry.** A service mesh is not included yet: mTLS between services is not a stated requirement and the team would carry the operational cost; revisit if zero-trust service-to-service authentication is mandated.

## Tenancy and isolation
| Layer | Control |
|---|---|
| Environment | Separate clusters and AWS accounts for prod and non-prod |
| Compliance scope | PCI workloads in a dedicated cluster (scope reduction) |
| Team | Namespace, RBAC group, ResourceQuota, LimitRange, NetworkPolicy, cost labels ([`manifests/team-namespace.yaml`](manifests/team-namespace.yaml)) |
| Workload | Pod Identity per service account, restricted securityContext ([`manifests/payments-api.yaml`](manifests/payments-api.yaml)) |
| Nodes | Karpenter NodePools; dedicated tainted pools for GPU or noisy workloads ([`manifests/karpenter-nodepool.yaml`](manifests/karpenter-nodepool.yaml)) |

## Platform components
EKS (private endpoint, access entries mapped to IdP groups, control plane logs to CloudWatch), Amazon VPC CNI with prefix delegation and a secondary CIDR for pods, Karpenter (Spot + on-demand, Graviton preferred), AWS Load Balancer Controller with Gateway API, cert-manager, external-dns, External Secrets Operator to Secrets Manager, Kyverno (signed images, no :latest, required labels, restricted PSA), Argo CD with ApplicationSets, ADOT/OTel collectors to Amazon Managed Service for Prometheus, Fluent Bit to CloudWatch Logs, Velero or AWS Backup for EKS, OpenCost or EKS split cost allocation.

Cluster IaC: Terraform with the community `terraform-aws-modules/eks/aws` module pinned to a reviewed major version (argument names changed between majors; check the module's upgrade guide) or EKS Auto Mode if the team prefers less node management.

Diagram: [`diagrams/eks-platform-model.yaml`](diagrams/eks-platform-model.yaml).

```mermaid
---
title: EKS multi-team platform - production cluster
---
flowchart LR
  dev(["Developers"])
  git[/"GitOps repo<br/>env overlays"/]
  obs[/"AMP + Managed Grafana<br/>OTel collectors"/]
  subgraph acct["AWS account: platform-prod"]
    subgraph vpc["VPC (3 AZ, private subnets)"]
      alb["ALB via Gateway API<br/>AWS Load Balancer Controller"]
      rds[("Aurora PostgreSQL<br/>per team, Pod Identity auth")]
      subgraph eks["EKS cluster prod-eu1"]
        subgraph sys["Namespace: platform-system"]
          argocd["Argo CD<br/>ApplicationSets per team"]
          kyv["Kyverno<br/>admission policies"]
          karp["Karpenter<br/>NodePools"]
        end
        subgraph gw["Namespace: gateway-system"]
          gwp["Gateway + HTTPRoutes"]
        end
        subgraph pay["Namespace: payments (restricted PSA)"]
          payapi["payments-api<br/>Deployment x3"]
        end
        subgraph ord["Namespace: orders (restricted PSA)"]
          ordapi["orders-api<br/>Deployment x3"]
        end
      end
    end
  end
  dev -->|"Pull request"| git
  argocd -->|"Pull desired state"| git
  argocd -->|"Sync manifests"| payapi
  kyv -->|"Admit only signed, compliant pods"| payapi
  alb -->|"HTTPS"| gwp
  gwp -->|"HTTPRoute /payments"| payapi
  gwp -->|"HTTPRoute /orders"| ordapi
  payapi -->|"TLS 5432"| rds
  karp -->|"Provision nodes for pending pods"| payapi
  payapi -.->|"Metrics, traces"| obs
  classDef external fill:#F3F5F8,stroke:#6B7280,stroke-dasharray:4 3
  classDef database fill:#E8F4F8,stroke:#1F2A44
  classDef firewall fill:#FDECEC,stroke:#D64545
  class git,obs external
  class rds database
  style acct fill:none,stroke:#1F2A44,stroke-dasharray:6 4
  style vpc fill:none,stroke:#0FA3B1,stroke-dasharray:6 4
  style eks fill:none,stroke:#7C3AED,stroke-dasharray:6 4
  style sys fill:none,stroke:#6B7280,stroke-dasharray:6 4
  style gw fill:none,stroke:#6B7280,stroke-dasharray:6 4
  style pay fill:none,stroke:#D64545,stroke-dasharray:6 4
  style ord fill:none,stroke:#D64545,stroke-dasharray:6 4
```

## Validation
| Scenario | Outcome |
|---|---|
| AZ loss | Replicas spread across zones, PDBs, Karpenter replaces capacity |
| Spot interruption | Interruption handling via Karpenter's SQS queue; PDBs protect availability |
| Team exceeds capacity | Quota blocks, alert to team; no impact on other tenants |
| Compromised pod | Restricted PSA, no host access, IMDS hop limit 1, scoped Pod Identity, default-deny network |
| Upgrade | Non-prod first; deprecated API scan in CI; blue/green cluster for major jumps |

`python skills/archwyn/scripts/validate_artifacts.py examples/kubernetes-platform` reports no errors or warnings for the manifests.

## Roadmap (ranges)
Thinnest viable platform for 2 pilot teams in 8 to 12 weeks; onboarding remaining teams over 3 to 6 months; scorecards and self-service portal later.

## Cost (method)
EKS cluster fees per cluster-hour, EC2 (Spot/on-demand/Savings Plans), NAT and data transfer, ALBs, managed Prometheus ingestion and queries, CloudWatch Logs ingestion. Allocate per namespace. All unverified until priced.
