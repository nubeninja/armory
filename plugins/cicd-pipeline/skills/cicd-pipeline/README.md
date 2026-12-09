# cicd-pipeline skill

Designs, writes and reviews CI/CD pipelines for GitHub Actions, GitLab CI and Azure Pipelines with secure defaults: least-privilege tokens, pinned actions, OIDC to the cloud, build once and promote, and gated production deploys.

- **Plugin:** [cicd-pipeline](../../README.md) · **Role:** devops · **Version:** 0.1.0
- **Install:** `/plugin install cicd-pipeline@armory`, or the whole DevOps bundle with `/plugin install devops-pack@armory`

## When it triggers

When you ask to create, fix, speed up, harden or review a pipeline or workflow file, set up deploys to a cloud, or add tests, scans, SBOMs or signing to CI. For example: "Write a GitHub Actions workflow that tests on PRs and deploys to AWS on a tag", or "Review our workflows for security problems".

## Slash commands

| Command | Arguments | What it does |
|---|---|---|
| `/cicd-pipeline:cicd-pipeline` | `[create\|review\|fix] [workflow path or goal]` | Run the skill directly |

## Inputs and outputs

- **Reads:** existing workflows, build files, lockfiles, Dockerfiles and deploy config.
- **Writes:** workflow files (or a diff), a findings table in review mode, and a short list of what you must set up (OIDC role, environments, reviewers).

## Folder contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Pipeline shape, security defaults, review method, validation |
| `references/github-actions-hardening.md` | Hardened template, OIDC trust for AWS, Azure and GCP, injection examples, checklist |

## Requirements

None. Optional: `actionlint` and `zizmor` for validation.

## Works well with

- [container-hardening](../../../container-hardening/skills/container-hardening/README.md) for the image the pipeline builds.
- [terraform-review](../../../terraform-review/skills/terraform-review/README.md) for IaC plan and scan steps.

## Limits

Does not push, open PRs, run workflows or create cloud roles; it prints the commands. Action SHAs must be looked up, and are left as `<PIN_SHA>` when it cannot.
