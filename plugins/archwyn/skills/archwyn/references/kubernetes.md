# Kubernetes and Container Architecture

Cluster design, node pools, networking/CNI, ingress and Gateway API, service mesh, Helm, operators, RBAC, network policies, pod security, autoscaling, HA, multi-cluster, hardening and scheduling.

> Version-sensitive: Kubernetes ships about three minor releases a year and each managed provider has its own support window. Check kubernetes.io release notes, the deprecated API migration guide, and the EKS/AKS/GKE version calendars before stating versions or feature status. Note: PodSecurityPolicy was removed in v1.25 (use Pod Security Admission); the community ingress-nginx project announced its retirement (best-effort maintenance ending around March 2026), so prefer Gateway API implementations or a maintained ingress controller for new designs and verify current status.

## Contents
1. Should this run on Kubernetes?
2. Managed Kubernetes comparison
3. Cluster topology
4. Node pools and compute
5. Networking and CNI
6. Ingress, Gateway API and service mesh
7. Security hardening
8. Autoscaling
9. High availability and resilience
10. Storage and stateful workloads
11. Packaging: Helm, Kustomize, operators
12. Observability
13. Multi-cluster architecture
14. Production readiness checklist
15. Manifest standards

---

## 1. Should this run on Kubernetes?

Kubernetes is a platform for building platforms. Recommend it when several of these hold: many services and teams, need for portability across environments, rich ecosystem needs (operators, service mesh, GPU scheduling), existing Kubernetes skills, or hybrid/edge consistency.

Prefer managed serverless/containers (Cloud Run, Container Apps, ECS Fargate, App Service, Lambda) when: few services, small team, no platform team, spiky or low traffic, or simple HTTP/event workloads. State this explicitly when it applies.

## 2. Managed Kubernetes comparison

| | EKS | AKS | GKE | OpenShift (ROSA/ARO/self-managed) |
|---|---|---|---|---|
| Hands-off node mode | EKS Auto Mode | AKS Automatic | GKE Autopilot | n/a (managed services handle infra) |
| Node autoscaling | Karpenter, Cluster Autoscaler, Auto Mode | Cluster Autoscaler, Node Auto Provisioning (Karpenter-based) | Cluster Autoscaler, node auto-provisioning, Autopilot | Machine autoscaler |
| Pod identity | EKS Pod Identity, IRSA | Microsoft Entra Workload ID | Workload Identity Federation for GKE | Cloud-specific (STS on ROSA, workload identity on ARO) |
| Default CNI | Amazon VPC CNI (routable pod IPs) | Azure CNI (overlay or VNet), Cilium-powered dataplane option | GKE Dataplane V2 (Cilium-based), VPC-native | OVN-Kubernetes |
| Control plane pricing | Per-cluster hourly fee (check current) | Free tier and Standard/Premium tiers (check) | Per-cluster fee with free tier credit (check) | Subscription-based |

Never quote the fees from memory; check provider pricing pages.

## 3. Cluster topology

Decisions:
- **Cluster count:** separate prod and non-prod at minimum; separate clusters for different compliance scopes or very different upgrade/risk profiles. Avoid one cluster per microservice.
- **Regional vs zonal:** production control planes and node pools span 3 AZs (EKS control plane is always multi-AZ; AKS with availability zones; GKE regional clusters).
- **Private clusters:** private API endpoint (or restricted public endpoint with authorized networks), private nodes, egress via NAT/firewall.
- **Account/subscription/project placement:** clusters in dedicated platform accounts per environment, or in workload accounts when a team owns the cluster.

## 4. Node pools and compute

- System node pool (critical add-ons, tainted) and workload pools; separate pools for GPU, high-memory, Arm (Graviton/Ampere/Axion), Spot/preemptible, Windows.
- Use taints/tolerations and node affinity to steer workloads; topology spread constraints across zones.
- Spot for stateless, fault-tolerant workloads with PodDisruptionBudgets and graceful termination handling; diversify instance types.
- Node OS: provider-optimized (Bottlerocket, Azure Linux, Container-Optimized OS) for smaller attack surface.
- Node lifecycle: automated image updates; surge upgrades; drain respecting PDBs.

## 5. Networking and CNI

| CNI | Notes |
|---|---|
| Amazon VPC CNI | Pods get VPC IPs; plan IP space (prefix delegation, custom networking/secondary CIDRs); security groups for pods |
| Azure CNI Overlay | Pods use an overlay CIDR, saving VNet space; Azure CNI powered by Cilium for eBPF dataplane and network policy |
| GKE Dataplane V2 | eBPF (Cilium-based), built-in network policy and logging |
| Cilium | eBPF dataplane, network policy (L3 to L7), Hubble observability, kube-proxy replacement, cluster mesh; CNCF graduated |
| Calico | Network policy, BGP, eBPF option; widely used |

Plan: pod CIDR, service CIDR, node subnets, IP exhaustion strategy, egress control (NAT, egress gateways), DNS (CoreDNS scaling, NodeLocal DNSCache).

## 6. Ingress, Gateway API and service mesh

- **Gateway API** (GA for core HTTP routing since v1.0, 2023) is the successor to Ingress: GatewayClass, Gateway (infra owner), HTTPRoute/GRPCRoute (app owner). Role separation suits multi-tenant platforms. Implementations: cloud controllers (AWS Load Balancer Controller / VPC Lattice, AKS Application Gateway for Containers, GKE Gateway controller), Envoy Gateway, Istio, Cilium, NGINX Gateway Fabric, Kong, Traefik and others.
- **Ingress:** still supported; choose a maintained controller.
- **Service mesh:** adds mTLS, traffic management, and L7 telemetry. Costs: complexity, resource overhead, upgrade burden. Options: Istio (sidecar or ambient mode), Linkerd, Cilium service mesh, cloud-managed offerings (check current status of each provider's managed mesh). Recommend only for concrete needs: zero-trust mTLS across many services, fine-grained traffic shifting, multi-cluster service discovery. Otherwise prefer simpler options (Gateway API + NetworkPolicy + app-level TLS).

## 7. Security hardening

Reference: CIS Kubernetes Benchmark and provider CIS benchmarks (EKS, AKS, GKE), NSA/CISA Kubernetes Hardening Guide, Kubernetes security docs.

- **API access:** private endpoint, IdP integration (OIDC/Entra/IAM), no static admin kubeconfigs, RBAC bound to groups, least privilege; avoid `cluster-admin` bindings; audit logs enabled and exported.
- **RBAC:** namespace-scoped Roles for teams; separate read-only, developer, operator roles; restrict `secrets` read, `pods/exec`, `escalate`, `bind`, `impersonate`.
- **Pod Security Admission:** enforce `restricted` for app namespaces, `baseline` only with justification; system namespaces exempted deliberately.
- **Policy engine:** Kyverno or Gatekeeper for: required labels, resource limits, allowed registries, signed images, no `latest` tag, no hostPath/hostNetwork/privileged, read-only root filesystem.
- **Network policies:** default deny ingress and egress per namespace; explicit allows; DNS egress allow; egress to cloud metadata endpoint restricted (block IMDS from pods unless needed; use IMDSv2 with hop limit on AWS).
- **Workload identity:** per-service-account cloud identity; no node-level broad roles.
- **Secrets:** envelope encryption with KMS; external secret stores via External Secrets Operator or CSI driver.
- **Supply chain:** signed images, admission verification, SBOMs, registry scanning (see `devsecops.md`).
- **Runtime:** Falco or provider runtime detection; seccomp `RuntimeDefault`; AppArmor/SELinux; drop all capabilities.
- **Container runtime security:** containerd with minimal node OS; restrict privileged containers; consider sandboxed runtimes (gVisor/GKE Sandbox, Kata) for untrusted code.

## 8. Autoscaling

| Layer | Tool |
|---|---|
| Pods (CPU/memory/custom metrics) | HorizontalPodAutoscaler (autoscaling/v2) |
| Pods (event-driven, scale to zero) | KEDA |
| Pod right-sizing | VerticalPodAutoscaler (recommendation mode first), in-place pod resize (check feature status) |
| Nodes | Karpenter, Cluster Autoscaler, Auto Mode/Autopilot/NAP |

Set requests based on observed usage; limits for memory; consider not setting CPU limits for latency-sensitive services (throttling) while using requests for scheduling; document the choice.

## 9. High availability and resilience

- Replicas >= 2 (3 for critical) spread across zones (topologySpreadConstraints), PodDisruptionBudgets, readiness/liveness/startup probes, graceful shutdown (preStop, terminationGracePeriodSeconds).
- Control plane HA is provider-managed in EKS/AKS(with SLA tier)/GKE regional.
- Backups: Velero or provider backup (AWS Backup for EKS, AKS Backup, Backup for GKE) for cluster resources and persistent volumes; GitOps repo is the primary source for manifests.
- Cluster-level DR: rebuild via IaC + GitOps in another region; data replicated separately.
- Chaos testing: Chaos Mesh, LitmusChaos, provider fault injection.

## 10. Storage and stateful workloads

- CSI drivers for block (EBS, Azure Disk, PD/Hyperdisk) and file (EFS, Azure Files, Filestore).
- Prefer managed databases over running databases in Kubernetes unless there is a strong reason (portability, cost at scale, edge) and an operator with proven maturity (for example CloudNativePG, Strimzi for Kafka). State the operational burden.
- StatefulSets with zone-aware volume topology; volume snapshots; backup tested.

## 11. Packaging: Helm, Kustomize, operators

- **Helm:** charts with values schema (`values.schema.json`), pinned chart versions, `helm lint`, chart testing (ct), OCI registries for charts. Avoid templating secrets into values files.
- **Kustomize:** overlays per environment; good with GitOps; can render Helm charts.
- **Operators:** encode operational knowledge for complex software (databases, Kafka, certificates). Evaluate maturity (capability levels), community health and upgrade path before adopting.

## 12. Observability

- Metrics: Prometheus (or managed Prometheus), kube-state-metrics, node exporter; Grafana dashboards.
- Logs: Fluent Bit / OTel Collector to a backend (CloudWatch, Azure Monitor, Cloud Logging, Loki, OpenSearch, Datadog).
- Traces: OpenTelemetry SDKs + Collector; mesh telemetry if present.
- Cost: OpenCost / Kubecost, provider split cost allocation (for example EKS split cost allocation data, GKE cost allocation).
- Alerts on: node pressure, pod restarts, pending pods, PVC capacity, certificate expiry, API server errors, SLO burn rates.

## 13. Multi-cluster architecture

Patterns: replicated (same apps in several clusters behind global LB), partitioned (different apps per cluster), and federated service discovery (mesh multi-cluster, Cilium Cluster Mesh, GKE multi-cluster services). Management via GitOps ApplicationSets / Flux with cluster-specific overlays, fleet tooling (GKE fleets, Azure Kubernetes Fleet Manager, OpenShift ACM, Rancher). Keep clusters as identical as possible; drift is the main operational risk.

## 14. Production readiness checklist

- [ ] Cluster created by IaC, add-ons by GitOps, versions pinned and within provider support.
- [ ] Private API endpoint; IdP-based RBAC; audit logs exported.
- [ ] Pod Security Admission restricted; policy engine enforcing baseline rules.
- [ ] Default-deny NetworkPolicies; egress controlled.
- [ ] Workload identity; secrets from external store; etcd encryption with KMS.
- [ ] Node pools across 3 AZs; Spot only for tolerant workloads; autoscaling configured.
- [ ] Requests/limits, probes, PDBs, topology spread for all workloads.
- [ ] Observability: metrics, logs, traces, dashboards, SLO alerts.
- [ ] Backup and restore tested; cluster rebuild runbook tested.
- [ ] Upgrade runbook and cadence; deprecated API checks (for example kubent, pluto) in CI.
- [ ] Cost allocation by namespace/team.

## 15. Manifest standards

Every Deployment generated by this skill includes: labels (`app.kubernetes.io/name`, `app.kubernetes.io/part-of`, `app.kubernetes.io/version`, team/owner), resource requests and memory limits, readiness and liveness probes, `securityContext` (runAsNonRoot, readOnlyRootFilesystem, allowPrivilegeEscalation: false, capabilities drop ALL, seccompProfile RuntimeDefault), pinned image tag or digest, a ServiceAccount with automountServiceAccountToken false unless needed, a PodDisruptionBudget when replicas > 1, and topology spread across zones. Pair with a NetworkPolicy. Validate with `scripts/validate_artifacts.py` and recommend `kubeconform` + `kube-score`/`polaris` in CI.
