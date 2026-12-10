---
name: gitops
description: Designs, sets up, reviews and debugs GitOps delivery to Kubernetes with Argo CD or Flux, covering repo layout, environment promotion, sync policies, secrets, image automation and multi-cluster. Use when the user mentions Argo CD, Flux, ApplicationSet, Kustomization or HelmRelease, asks how to structure a GitOps repo or promote between environments, or asks why an app is OutOfSync, Degraded or not reconciling.
argument-hint: "[design|review|debug] [app, repo path or symptom]"
metadata:
  version: "0.1.0"
  version: "0.1.0"
  role: devops
  lifecycle: run
---

# GitOps

Git is the source of truth; the cluster converges to it. Keep changes reviewable as PRs, keep promotion explicit, and never fix drift by hand without putting the fix in Git.

## 1. Detect the setup

- **Argo CD:** `Application`, `ApplicationSet`, `AppProject` manifests (`argoproj.io`).
- **Flux:** `GitRepository`, `OCIRepository`, `Kustomization`, `HelmRelease`, `ImagePolicy` (`*.toolkit.fluxcd.io`), usually under `clusters/<name>/`.
- Templating: Kustomize overlays, Helm charts and values, or plain manifests.
- If neither tool is installed yet, recommend one based on the team: Argo CD for a UI, app-centric view and many teams; Flux for a lightweight, controller-only, Git- or OCI-native setup. Both are CNCF graduated. Check the current release and upgrade notes in the official docs before pinning a version.

## 2. Design mode

Recommend a layout and explain why. Default:

```
apps/<app>/base/                 # shared manifests or chart values
apps/<app>/overlays/<env>/       # per-environment patches: replicas, image tag/digest, config
clusters/<cluster>/              # what each cluster runs (Argo apps or Flux Kustomizations)
infrastructure/                  # cluster add-ons: ingress, cert-manager, external-secrets, policies
```

- **Environments are folders, not branches.** Promotion is a PR that changes the overlay (usually the image digest) for the next environment. Automate dev with image automation; promote staging and production by PR with review.
- **One app per Application or Kustomization**, generated for many clusters or environments with an ApplicationSet (Argo) or per-cluster Kustomizations (Flux).
- **Order dependencies** explicitly: sync waves (Argo) or `dependsOn` (Flux) so CRDs and add-ons come before apps.
- **Sync policy:** automated sync with `prune` and `selfHeal` (Argo) or `prune: true` (Flux) for most apps. Leave production manual only when the team needs a human trigger, and say what that costs.
- **Secrets never in plain Git.** Use External Secrets Operator with a cloud secret manager (preferred), or SOPS with age or KMS, or Sealed Secrets. Plain Kubernetes Secrets in Git are a Critical finding even if base64-encoded.
- **Access:** AppProjects (Argo) or per-tenant service accounts and namespaces (Flux) restrict which repos, clusters and namespaces each team can deploy to. SSO for the Argo UI; no shared admin password.
- **Health:** readiness probes and health checks so a sync is reported healthy only when the app works; notifications to chat for sync failures and degraded health.

## 3. Review mode

Check the repo against section 2 and report findings as a table (Severity, File, Finding, Fix). Typical findings: secrets in Git, branch-per-environment, `targetRevision: HEAD` or floating tags in production, images by mutable tag instead of digest, missing AppProject restrictions, cluster-admin for every app, no prune (orphaned resources pile up), CRDs and apps in one wave.

## 4. Debug mode

Work from the outside in and quote the evidence at each step. Read-only commands first.

**Argo CD**
1. `argocd app get <app>` (or `kubectl get application <app> -n argocd -o yaml`): sync status, health, conditions, last operation message.
2. `argocd app diff <app>`: what differs between Git and the cluster.
3. Source errors: repo URL, `targetRevision`, path, Helm values or Kustomize build errors (`kustomize build <path>` locally).
4. Resource errors: `kubectl describe` and `kubectl get events` for the failing resources; check admission webhooks and policy denials.
5. Permanent OutOfSync: fields mutated by controllers (replicas from an HPA, defaults, webhook-injected fields). Fix with `ignoreDifferences` scoped to that field, or by removing the field from Git.
6. Controller side: `argocd-application-controller` and `argocd-repo-server` logs for timeouts, rate limits and auth.

**Flux**
1. `flux get all -A` and `flux get kustomizations -A`, `flux get helmreleases -A`: ready status and messages.
2. Source first: `flux get sources git -A` (or `oci`); fetch and auth errors stop everything downstream.
3. `flux events --for Kustomization/<name> -n <ns>` and `kubectl describe` on the failing object.
4. Build errors: `flux build kustomization <name> --path <path>` or `kustomize build` locally; dependency waits from `dependsOn`.
5. HelmRelease failures: `helm history` and the release's last error; check remediation settings and stuck installs.
6. Controller logs: `flux logs --kind=<Kind> --name=<name> -n <ns>`.

Finish with root cause, the evidence, the fix as a Git change, and how to verify (sync status Healthy and Synced, or Ready=True).

## 5. Rules

- Do not run `argocd app sync`, `flux reconcile`, `kubectl apply/delete/edit`, rollbacks or suspend/resume without asking. Propose the Git change and the command instead.
- Never print secret values from the cluster or the repo.
- Verify version-specific fields and flags against the tool's documentation for the version in use.
