---
name: cicd-pipeline
description: Designs, writes and reviews CI/CD pipelines for GitHub Actions, GitLab CI and Azure Pipelines with secure defaults. Use when the user asks to create, fix, speed up, harden or review a pipeline or workflow file, set up deploys to a cloud, add tests, scans, SBOMs or signing to CI, or asks why a workflow is slow or failing.
argument-hint: "[create|review|fix] [workflow path or goal, e.g. 'deploy to AWS on tag']"
metadata:
  version: "0.1.0"
  version: "0.1.0"
  role: devops
  lifecycle: build
---

# CI/CD pipeline

Build pipelines that are fast, reproducible and hard to abuse. Facts come from the repository: read the existing workflows, build files and deploy targets before writing anything.

## 1. Understand the repo first

1. Find the CI system: `.github/workflows/`, `.gitlab-ci.yml`, `azure-pipelines.yml`, `Jenkinsfile`. Use the one already in use; do not introduce a second system.
2. Find how the project builds and tests (package manager, lockfile, `Makefile`, `Dockerfile`, test command) and where it deploys (cloud, Kubernetes, registry, package index).
3. Ask only for facts that change the design and cannot be read from the repo: target environments, who approves production, branch and release model. Otherwise state assumptions and continue.

## 2. Pipeline shape

Default flow, trimmed to what the repo needs:

| Stage | Runs on | Contents |
|---|---|---|
| Verify | every PR and push | lint, type check, unit tests, IaC and workflow lint |
| Security | every PR | secret scan, dependency scan, SAST, IaC scan; fail on high and critical |
| Build | main and tags | build once, produce one immutable artifact (image digest or package), SBOM, provenance, signature |
| Deploy | after build | same artifact promoted dev → staging → production; production behind an environment with required reviewers |

- **Build once, promote the same artifact.** Deploy by image digest or package checksum, never by rebuilding per environment.
- **Fast feedback.** Cache dependencies keyed on the lockfile, run independent jobs in parallel, use path filters in monorepos, and set `concurrency` so a new push cancels stale PR runs (never cancel production deploys).
- **Timeouts on every job** (`timeout-minutes` / `timeout`), so a hung job cannot burn runner minutes.

## 3. Security defaults (apply to every pipeline you write or review)

GitHub Actions:
- `permissions: {}` at the top level; grant each job only what it needs (`contents: read`, `id-token: write` for OIDC, `packages: write` to push).
- Pin every third-party action to a full commit SHA with a version comment: `uses: owner/action@<40-char sha> # vX.Y.Z`. Look the SHA up; never invent one. If you cannot look it up, write `<PIN_SHA>` and say so.
- `actions/checkout` with `persist-credentials: false` unless a later step must push.
- Never use `pull_request_target` or `workflow_run` together with checking out or running PR code.
- Never put `${{ github.event.* }}` or other user-controlled values directly in `run:`. Pass them through `env:` and quote them (`"$TITLE"`).
- Cloud access through OIDC federation (AWS IAM role, Azure federated credential, GCP Workload Identity Federation), scoped to repo, branch or environment. No long-lived cloud keys in secrets.
- Secrets only in the jobs and environments that need them; production secrets only in the production environment.

GitLab CI and Azure Pipelines: the same rules in their terms. Pin `include:` templates and images by digest or exact tag, use protected branches and protected variables, OIDC `id_tokens` (GitLab) or workload identity service connections (Azure), and manual or approval gates for production.

Supply chain: generate an SBOM (for example Syft), sign images and attest provenance (for example Cosign keyless, or GitHub artifact attestations), and pin tool versions installed in CI. Install tools from lockfiles, not with ad-hoc `npm install -g` or `pip install` of unpinned packages.

## 4. Review mode

When asked to review, read every workflow and report findings in this table, most severe first:

| Severity | File:line | Finding | Why it matters | Fix |
|---|---|---|---|---|

Severity: **Critical** (secret exposure, code execution from untrusted input, write tokens on PR code), **High** (unpinned third-party actions, long-lived cloud keys, no production gate), **Medium** (missing timeouts, broad permissions, rebuild per environment), **Low** (speed and hygiene). Then give the corrected file or a diff. Confirm what is already done well in one line each.

## 5. Validate before you finish

Run what is available and report the result; say which tools were missing:
- `actionlint` and `zizmor` for GitHub Actions.
- `gitlab-ci-lint` (or the CI Lint API) for GitLab; `az pipelines` validation for Azure.
- Run the repo's own test command locally if it is quick.

## 6. Rules

- Do not push, open PRs, trigger workflows, create cloud roles or change repository settings without asking. Print the commands or settings instead.
- Never print or commit secret values. Use placeholders such as `<AWS_ROLE_ARN>`.
- Mark anything you could not verify (an action SHA, a runner label, a cloud role name) as an assumption.
- Keep the output to the files you changed plus a short summary: what the pipeline does, what the user must set up (OIDC role, environments, reviewers), and what you validated.

See `references/github-actions-hardening.md` for a hardened GitHub Actions template and OIDC snippets for AWS, Azure and GCP.
