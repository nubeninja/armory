# Example engagement: Secure CI/CD platform (GitLab, Terraform, Kubernetes, GitOps)

> Acceptance scenario 6: *"Design a secure CI/CD platform using GitLab, Terraform, Kubernetes, GitOps and security scanning."* Fictional client; no prices quoted.

## Recommendation
**GitLab CI for build, test and scanning on ephemeral isolated runners; Terraform pipelines with OIDC federation (no static cloud keys) and plan-on-MR / apply-on-merge; Argo CD pull-based GitOps from a separate environment repo; signed images with SBOM attestations verified by Kyverno at admission; the same policy intent enforced in three places (MR, pipeline, admission).** Build once and promote the same digest through environments by merge request.

## Pipeline controls
| Control | Where | Tool (example) |
|---|---|---|
| Secret scanning | MR, pipeline | gitleaks |
| SAST | MR | Semgrep |
| Dependency and license scanning | MR, nightly | Trivy fs |
| IaC and manifest scanning | MR | Checkov, Conftest ([`policies/conftest`](policies/conftest/kubernetes.rego)) |
| Image scanning | Build, registry | Trivy image |
| SBOM | Build | Trivy CycloneDX, attached as attestation |
| Signing | Build | Cosign keyless with GitLab OIDC identity |
| Admission | Cluster | Kyverno verifyImages + disallow `:latest` ([`policies/kyverno`](policies/kyverno/require-signed-images.yaml)) |
| Promotion | Env repo MR | Manual approval for production (protected environment) |
| Cloud access | Pipelines | OIDC `id_tokens` (GitLab) / `id-token: write` (GitHub) to scoped roles |

Artifacts (all **EXAMPLE**): [`.gitlab-ci.yml`](.gitlab-ci.yml), [`github-actions/terraform.yml`](github-actions/terraform.yml) (copy to `.github/workflows/` to use it) (equivalent Terraform flow for GitHub users; action SHAs deliberately left as `<SHA>` placeholders so you pin verified commits), [`app/Dockerfile`](app/Dockerfile), [`gitops/argocd-application.yaml`](gitops/argocd-application.yaml).

`python skills/archwyn/scripts/validate_artifacts.py examples/enterprise-devsecops` reports 0 errors. It flags the 6 unpinned `<SHA>` placeholders in the GitHub workflow on purpose.

## Trade-offs
| Choice | Alternative | Why |
|---|---|---|
| GitOps pull (Argo CD) | CI pushes with kubectl/helm | No cluster credentials in CI; drift correction; audit trail in Git |
| Separate env repo | Same repo, per-env directories | Clear promotion MRs and permissions; cost: two repos to manage |
| Keyless signing | Key-pair signing | No key management; depends on OIDC issuer and transparency log availability (consider a private Sigstore for air-gapped) |
| Block on critical with fix only | Block on all high | Avoids gate fatigue; track exceptions with expiry |

## Risks
Runner compromise (mitigate: ephemeral runners, no privileged Docker where possible; consider Kaniko/BuildKit rootless), scanner noise (tune, baseline), GitLab availability for deploys (Argo CD keeps last state; break-glass procedure).

## Roadmap (ranges)
Pipeline templates and scanning 3 to 5 weeks; signing + admission 2 to 4 weeks (audit mode first); GitOps migration per team 1 to 2 weeks each.

Diagram: [`diagrams/devsecops-model.yaml`](diagrams/devsecops-model.yaml).

```mermaid
---
title: DevSecOps platform - GitLab CI, Terraform, GitOps to Kubernetes
---
flowchart LR
  dev(["Developer"])
  vault[/"Secrets Manager / Vault<br/>External Secrets Operator"/]
  subgraph gitlab["GitLab (self-managed or SaaS)"]
    repo["App repo<br/>protected main, CODEOWNERS"]
    envrepo["Env config repo<br/>Kustomize overlays"]
    reg[("Container registry<br/>signed images + SBOM attestations")]
    subgraph ci["Ephemeral CI runners (isolated, no standing cloud creds)"]
      scans["Scans<br/>gitleaks, Semgrep, Trivy, Checkov, Conftest"]
      build["Build, SBOM, sign<br/>Docker, Trivy, Cosign keyless"]
      tf["Terraform plan/apply<br/>OIDC to cloud role"]
    end
  end
  subgraph cloud["Cloud account: platform-prod"]
    subgraph k8s["Kubernetes cluster"]
      argo["Argo CD<br/>pull-based sync"]
      kyv["Kyverno<br/>verify signatures at admission"]
      app["payments-api<br/>namespaced workload"]
    end
  end
  dev -->|"Merge request"| repo
  repo -->|"Pipeline on MR"| scans
  scans -->|"Gate: no critical findings"| build
  build -->|"Push digest + attestations"| reg
  build -->|"MR: bump image digest"| envrepo
  tf -->|"Provision cluster + add-ons"| argo
  argo -->|"Pull desired state"| envrepo
  argo -->|"Sync"| app
  kyv -->|"Admit if signed"| app
  app -->|"Fetch secrets at runtime"| vault
  classDef external fill:#F3F5F8,stroke:#6B7280,stroke-dasharray:4 3
  classDef database fill:#E8F4F8,stroke:#1F2A44
  classDef firewall fill:#FDECEC,stroke:#D64545
  class vault external
  style gitlab fill:none,stroke:#D64545,stroke-dasharray:6 4
  style ci fill:none,stroke:#6B7280,stroke-dasharray:6 4
  style cloud fill:none,stroke:#1F2A44,stroke-dasharray:6 4
  style k8s fill:none,stroke:#7C3AED,stroke-dasharray:6 4
```
