# container-hardening skill

Reviews and hardens Dockerfiles, container images and Kubernetes pod specs: minimal pinned base images, multi-stage builds, non-root users, no secrets in layers, vulnerability scanning, SBOMs, signing, and restricted pod security settings.

- **Plugin:** [container-hardening](../../README.md) · **Role:** devops · **Version:** 0.1.0
- **Install:** `/plugin install container-hardening@armory`, or `/plugin install devops-pack@armory`

## When it triggers

When you ask to write, review, slim down or secure a Dockerfile or image, fix image CVEs, or harden a Deployment or pod `securityContext`. For example: "Harden this Dockerfile and make it run as non-root" or "Our image has 40 critical CVEs, fix it".

## Slash commands

| Command | Arguments | What it does |
|---|---|---|
| `/container-hardening:container-hardening` | `[Dockerfile, image or manifest path] [focus]` | Run the skill directly |

## Inputs and outputs

- **Reads:** Dockerfiles, `.dockerignore`, build files and lockfiles, Kubernetes manifests or Helm values; scanner output if available.
- **Writes:** a findings table, a hardened Dockerfile and manifest (or diffs), and verification steps.

## Folder contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Dockerfile rules, supply-chain steps, restricted pod settings, output format |

## Requirements

None. Optional: `docker` or `buildx`, `hadolint`, `trivy` or `grype`, `syft`, `cosign`.

## Works well with

- [cicd-pipeline](../../../cicd-pipeline/skills/cicd-pipeline/README.md) to build, scan, sign and promote the image.
- [gitops](../../../gitops/skills/gitops/README.md) to deploy the hardened manifests.

## Limits

Does not push or sign images, or apply manifests, without asking. Base image digests must be looked up and are left as `<DIGEST>` when it cannot. A CVE counts as fixed only after a rescan.
