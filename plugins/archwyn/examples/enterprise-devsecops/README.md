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
