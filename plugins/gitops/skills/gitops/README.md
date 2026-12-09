# gitops skill

Designs, sets up, reviews and debugs GitOps delivery to Kubernetes with Argo CD or Flux: repo layout, environment promotion, sync policy, secrets, image automation, multi-cluster, and a step-by-step way to find why an app is not syncing.

- **Plugin:** [gitops](../../README.md) · **Role:** devops · **Version:** 0.1.0
- **Install:** `/plugin install gitops@armory`, or `/plugin install devops-pack@armory`

## When it triggers

When you mention Argo CD, Flux, ApplicationSet, Kustomization or HelmRelease, ask how to structure a GitOps repo or promote between environments, or ask why an app is OutOfSync, Degraded or not reconciling. For example: "Design a GitOps repo for 3 clusters and 2 environments" or "Why is payments-api stuck OutOfSync in Argo?"

## Slash commands

| Command | Arguments | What it does |
|---|---|---|
| `/gitops:gitops` | `[design\|review\|debug] [app, repo path or symptom]` | Run the skill directly |

## Inputs and outputs

- **Reads:** GitOps manifests, Kustomize overlays and Helm values; read-only `argocd`, `flux` and `kubectl` output when available.
- **Writes:** a recommended repo layout and manifests, a findings table, or a root cause with the evidence and the fix as a Git change.

## Folder contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Detection, design defaults, review checks and debug runbooks for Argo CD and Flux |

## Requirements

None. Optional: `kubectl`, `argocd`, `flux`, `kustomize`, `helm` with read access to the cluster.

## Works well with

- [cicd-pipeline](../../../cicd-pipeline/skills/cicd-pipeline/README.md) builds the image and opens the promotion PR.
- [container-hardening](../../../container-hardening/skills/container-hardening/README.md) for the workloads it deploys.

## Limits

Does not sync, reconcile, apply, delete or roll back without asking. Version-specific fields must be checked against the docs for the version you run.
