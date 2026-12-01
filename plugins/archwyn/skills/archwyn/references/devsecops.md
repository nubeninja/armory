# DevOps, DevSecOps and Infrastructure as Code

CI/CD architecture, GitOps, IaC standards (Terraform, Terragrunt, OpenTofu, CDK, CloudFormation, Bicep, Ansible), policy as code, security scanning, supply chain security, secrets, release management.

## Contents
1. Target capabilities
2. CI/CD platform selection
3. Pipeline reference architecture
4. GitOps
5. IaC standards
6. Terraform / OpenTofu repository patterns
7. Other IaC tools
8. Policy as code
9. Security scanning
10. Software supply chain security
11. Secrets in delivery
12. Release management and deployment strategies
13. Metrics
14. Snippets and pinning rules

---

## 1. Target capabilities

- Every change via pull/merge request with review and automated checks.
- Trunk-based development (or short-lived branches) with protected main.
- Build once, promote the same artifact through environments.
- Short-lived cloud credentials via OIDC; no static cloud keys in CI.
- Security checks shift left (pre-commit, PR) and are enforced in pipelines and at admission/deploy time.
- Infrastructure and policies as code; drift detection.
- Observability of the delivery system itself (DORA metrics).

## 2. CI/CD platform selection

| Platform | Strengths | Consider |
|---|---|---|
| GitHub Actions | Huge marketplace, OIDC to all clouds, reusable workflows, environments with protection rules | Third-party action risk: pin to commit SHAs; runner security for self-hosted |
| GitLab CI | Integrated SCM + CI + security scanners + registry; strong for self-managed | Tier-dependent features (security dashboards); runner fleet management |
| Azure DevOps | Mature pipelines, boards, approvals, strong in Microsoft estates | Check Microsoft's roadmap relative to GitHub |
| Jenkins | Flexible, self-hosted, huge plugin ecosystem | Plugin sprawl, security patching, controller as a pet; usually a modernization target |
| Cloud-native (CodePipeline/CodeBuild, Cloud Build/Cloud Deploy) | Native IAM integration | Less portable; fewer ecosystem features |
| Argo CD / Flux CD | GitOps CD for Kubernetes | Pair with a CI system for builds |

Recommend the platform aligned to the SCM the client already uses unless there is a strong reason otherwise.

## 3. Pipeline reference architecture

```
Developer → PR → [CI: lint, unit tests, SAST, secret scan, SCA, IaC scan, build]
             → merge → [build image, SBOM, sign, scan image, push to registry]
             → [deploy dev (auto)] → [integration tests, DAST]
             → [deploy staging (auto or GitOps PR)] → [performance/acceptance]
             → [manual approval / change record] → [deploy prod (progressive)]
             → [post-deploy verification, automated rollback on SLO breach]
```

Infrastructure pipeline:
```
PR → fmt/validate/lint → policy checks (OPA/Conftest, Checkov) → plan (per env) posted to PR
   → review → merge → apply dev → apply staging → approval → apply prod → drift detection (scheduled plan)
```

Separate identities per environment: the prod deploy role is only assumable from the protected branch/environment (OIDC subject claim conditions).

## 4. GitOps

Principles (OpenGitOps): declarative, versioned and immutable, pulled automatically, continuously reconciled.

| | Argo CD | Flux CD |
|---|---|---|
| Model | Application CRDs, UI-centric, ApplicationSets for multi-cluster/env generation | Toolkit of controllers (source, kustomize, helm, notification, image automation) |
| Multi-tenancy | Projects with RBAC | Namespaced tenants, service account impersonation |
| UI | Rich built-in UI | CLI-first; UIs available from third parties |
| Fit | Teams wanting visibility and app-centric workflows | Platform teams wanting composable, Git-native automation |

Repository patterns: app repo (source + Dockerfile + Helm chart) and environment/config repo (per-env values, Kustomize overlays); promotion by PR to the env repo (automated by CI or image automation). Avoid per-environment branches; prefer directories per environment.

## 5. IaC standards

Every IaC codebase must have:
- **Reusable modules** with clear inputs/outputs; versioned (Git tags or registry).
- **Environment separation:** separate state per environment and per blast-radius unit (network, platform, app); separate cloud accounts/subscriptions/projects.
- **Remote state with locking and encryption:** S3 (+ native lockfile or DynamoDB), Azure Storage (blob lease), GCS (native locking), Terraform Cloud/HCP Terraform, Spacelift, env0, Atlantis backends. Restrict state access; state can contain secrets.
- **Secure secret handling:** no secrets in variables files or code; read from secret managers at runtime or use ephemeral resources/values where the tool supports them (Terraform 1.10+ ephemeral values; verify).
- **Consistent naming:** `<org>-<env>-<region>-<app>-<resource>` or a documented convention; validate via variable validation.
- **Standard tagging:** owner, cost-center, environment, application, data-classification, managed-by. Use provider `default_tags` (AWS) or a tags module.
- **Input validation:** `validation` blocks, type constraints, preconditions/postconditions.
- **Version pinning:** `required_version` for Terraform/OpenTofu, `required_providers` with `~>` constraints, commit `.terraform.lock.hcl`, pin module versions (`?ref=vX.Y.Z` or registry version).
- **Automated testing:** `terraform validate`, `tflint`, `terraform test` (native, 1.6+) or Terratest, plan-based policy tests.
- **Policy enforcement:** OPA/Conftest, Sentinel, Checkov/Trivy custom policies in CI; cloud-native policies as backstop.
- **Documentation:** README per module (terraform-docs), examples directory, CHANGELOG.

## 6. Terraform / OpenTofu repository patterns

OpenTofu is the open-source fork (Linux Foundation) created after HashiCorp moved Terraform to the BSL in 2023; it stays largely compatible but features have diverged in places (for example state encryption in OpenTofu). Choose based on licensing policy and features needed; verify current compatibility.

Layout (monorepo, live + modules):
```
infra/
├── modules/                 # reusable, versioned
│   ├── network/
│   ├── eks-cluster/
│   └── ...
├── live/
│   ├── prod/
│   │   ├── eu-west-1/
│   │   │   ├── network/     # one state per component
│   │   │   └── platform/
│   └── nonprod/...
└── policies/                # OPA / Checkov custom checks
```

**Terragrunt** reduces repetition across many environments: `root.hcl` (formerly root `terragrunt.hcl`) defines remote state generation and provider config; each unit's `terragrunt.hcl` sets `terraform { source = ... }` and inputs; `dependency` blocks pass outputs; stacks (`terragrunt.stack.hcl`) generate units (newer feature; verify). Use when there are many near-identical environments; it adds a tool and conventions to learn.

**Workspaces:** fine for identical ephemeral environments; avoid as the main prod/non-prod separation (same backend and credentials).

## 7. Other IaC tools

| Tool | Notes |
|---|---|
| CloudFormation | Stacks, StackSets (multi-account/region), change sets, drift detection, Guard for policy |
| AWS CDK | Constructs (L1/L2/L3), `cdk synth` to CloudFormation, cdk-nag for policy checks, unit tests with assertions module |
| Bicep | Modules, AVM, `what-if`, Deployment Stacks with deny settings, `bicep lint`, PSRule for Azure |
| Pulumi | General-purpose languages; state backends; good for developer-centric teams |
| Crossplane | Kubernetes-native control plane for cloud resources (see `platform-engineering.md`) |
| Ansible | Configuration management and orchestration of OS/app config, network devices; idempotent roles; ansible-lint; Molecule tests; Vault for secrets. Use with IaC, not instead of it, for cloud provisioning |

## 8. Policy as code

| Engine | Where |
|---|---|
| OPA / Rego (Conftest) | Terraform plans (JSON), Kubernetes manifests, CI config |
| OPA Gatekeeper / Kyverno | Kubernetes admission control |
| Checkov / Trivy (misconfig) / KICS | IaC static analysis with built-in policies, custom policies |
| HashiCorp Sentinel | HCP Terraform/Enterprise |
| Cloud-native | SCPs/RCPs, Azure Policy, GCP Org Policy (runtime backstop) |

Pattern: same policy intent enforced in three places: PR (fast feedback), pipeline gate (enforce), cloud/admission (backstop for anything bypassing CI). Exceptions via annotations/skip comments must be reviewed and expire.

## 9. Security scanning

| Type | Stage | Example tools (open source / commercial) |
|---|---|---|
| Secret scanning | Pre-commit, PR, history | gitleaks, TruffleHog, GitHub/GitLab secret detection |
| SAST | PR | Semgrep, CodeQL, SonarQube, GitLab SAST |
| SCA (dependencies) | PR, scheduled | Dependabot/Renovate, Trivy, Grype, OWASP Dependency-Check, Snyk |
| IaC scanning | PR | Checkov, Trivy, KICS, tflint rulesets |
| Container image scanning | Build, registry, runtime | Trivy, Grype, registry scanners (ECR/Inspector, Defender, Artifact Analysis) |
| DAST | Staging | OWASP ZAP |
| CI config security | PR | zizmor (GitHub Actions), actionlint |
| License compliance | PR | Syft/Grype, FOSSA, ScanCode |

Gate policy: block on critical/high with fix available, warn otherwise; track exceptions. Avoid gates so noisy that teams bypass them.

## 10. Software supply chain security

- **SLSA** framework levels (build track) for provenance; generate provenance attestations in CI (for example GitHub artifact attestations, SLSA generators).
- **SBOM:** generate (Syft, Trivy) in SPDX or CycloneDX, attach as attestation, store with the artifact.
- **Signing:** Sigstore Cosign keyless signing with OIDC identity; verify at deploy time (Kyverno/Gatekeeper/Connaisseur, Binary Authorization on GCP, AKS image integrity, ECR signing with AWS Signer/Notation).
- **Dependencies:** pin versions and lockfiles; private package mirrors/proxies; Renovate/Dependabot for updates; review new dependencies.
- **Build integrity:** ephemeral, isolated runners; least-privilege tokens (`permissions:` block in GitHub Actions); no secrets in PR builds from forks; protected branches and required reviews; CODEOWNERS.
- **Base images:** minimal (distroless, Chainguard/Wolfi, Alpine where compatible, UBI), pinned by digest, rebuilt regularly.
- Reference: OpenSSF Scorecard, CIS Software Supply Chain guide, NIST SSDF (SP 800-218).

## 11. Secrets in delivery

- OIDC federation from CI to clouds (AWS IAM OIDC provider + role trust conditions on `sub`/`aud`; Azure workload identity federation; GCP Workload Identity Federation with attribute conditions).
- Runtime secrets pulled by workloads from secret managers; never baked into images.
- CI secret variables only for things that cannot be federated; masked, scoped to protected environments, rotated.
- Detect and revoke leaked secrets automatically; rotation runbook.

## 12. Release management and deployment strategies

| Strategy | Use | Requirements |
|---|---|---|
| Rolling | Default for stateless services | Health checks, backward-compatible changes |
| Blue/green | Fast rollback, major changes | Double capacity during switch, DB compatibility |
| Canary | Risky changes, high traffic | Traffic splitting (mesh, ingress, Argo Rollouts, Flagger, Lambda aliases, App Service slots), metric-based analysis |
| Feature flags | Decouple deploy from release | Flag management (OpenFeature, LaunchDarkly, etc.), flag cleanup |

Database changes: expand/contract pattern, migrations versioned (Flyway, Liquibase), backward compatible across one release.
Change management: automated change records for standard changes; CAB only for high-risk changes; link deployments to tickets for audit.

## 13. Metrics

DORA: deployment frequency, lead time for changes, change failure rate, failed deployment recovery time (formerly MTTR), plus reliability. Track pipeline duration, flaky test rate, security findings age, policy exception count.

## 14. Snippets and pinning rules

GitHub Actions OIDC to AWS (EXAMPLE; pin actions to full commit SHAs in production and verify the current release):
```yaml
permissions:
  id-token: write
  contents: read
jobs:
  plan:
    runs-on: ubuntu-latest
    environment: prod
    steps:
      - uses: actions/checkout@<full-commit-sha> # vX.Y.Z
      - uses: aws-actions/configure-aws-credentials@<full-commit-sha> # vX.Y.Z
        with:
          role-to-assume: arn:aws:iam::<account-id>:role/gha-terraform-plan-prod
          aws-region: eu-west-1
```
Trust policy condition (AWS): restrict `token.actions.githubusercontent.com:sub` to `repo:<org>/<repo>:environment:prod` and `aud` to `sts.amazonaws.com`.

Terraform provider pinning:
```hcl
terraform {
  required_version = ">= 1.6.0, < 2.0.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" } # v6 released mid-2025; verify current major before use
  }
}
```

Do not invent resource arguments. If unsure whether an argument exists in the current provider version, check the provider documentation on the Terraform Registry and say so.
