---
name: container-hardening
description: Reviews and hardens Dockerfiles, container images and Kubernetes pod specs with minimal pinned base images, multi-stage builds, non-root users, no secrets in layers, vulnerability scanning, SBOMs, image signing and restricted pod security settings. Use when the user asks to write, review, slim down or secure a Dockerfile or image, fix image CVEs, or harden a Deployment or pod securityContext.
argument-hint: "[Dockerfile, image or manifest path] [focus, e.g. size, cves, k8s]"
metadata:
  version: "0.1.0"
  version: "0.1.0"
  role: devops
  lifecycle: build
---

# Container hardening

Make images small, reproducible and least-privileged, and make pods run that way. Read the Dockerfile, the app's build files and its runtime needs (ports, writable paths, required capabilities) before changing anything.

## 1. Dockerfile rules

| Rule | How |
|---|---|
| Multi-stage build | Build tools and dev dependencies only in the build stage; copy just the artifact into the runtime stage |
| Minimal runtime base | Distroless, Chainguard/Wolfi, `-slim` or Alpine (watch musl compatibility), or `scratch` for static binaries. Pick per language and say why |
| Pin the base | `FROM image:tag@sha256:<digest>`. Look up the digest; never invent one. If you cannot look it up, write `<DIGEST>` and say so |
| Non-root | Create or use a non-root user and `USER <uid>` (numeric UID so Kubernetes `runAsNonRoot` can verify it) |
| No secrets in layers | No `ARG`/`ENV` secrets, no copied `.npmrc`/`.pypirc`/keys. Use BuildKit `RUN --mount=type=secret` and `--mount=type=ssh` |
| Small context | A `.dockerignore` excluding `.git`, `node_modules`, tests, local env files and credentials |
| Reproducible installs | Install from lockfiles (`npm ci`, `pip install --require-hashes`, `go mod download`); clean package caches in the same `RUN` |
| Layer order | Copy dependency manifests and install before copying source, so code changes do not bust the dependency cache |
| Exec form | `ENTRYPOINT ["app"]` / `CMD [...]` in JSON form so signals reach the process; use a tiny init (`tini`) if the app spawns children |
| No package managers or shells at runtime | Where the base allows it; they are tools for an attacker |
| Labels | OCI labels for source, revision and version |

## 2. Image supply chain

Suggest these and give the commands; run read-only ones if the tools are installed:
- Scan: `trivy image <image>` or `grype <image>`. Fix by rebuilding on a newer base first, then by upgrading the affected package. Report fixed and unfixed CVEs separately, and do not claim a CVE is fixed without a rescan.
- SBOM: `syft <image> -o spdx-json > sbom.spdx.json`.
- Sign and attest: `cosign sign <image>@<digest>` (keyless in CI) and attach the SBOM and provenance as attestations.
- Lint: `hadolint Dockerfile`.
- Rebuild regularly (for example weekly) so base image fixes arrive even without code changes.

## 3. Kubernetes runtime settings

For a Deployment, StatefulSet or Pod, aim for the Pod Security Standards **restricted** profile:

```yaml
spec:
  automountServiceAccountToken: false   # unless the app calls the API
  securityContext:
    runAsNonRoot: true
    runAsUser: 10001
    fsGroup: 10001
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: app
      image: registry.example.com/app@sha256:<DIGEST>
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities:
          drop: ["ALL"]
      resources:
        requests: { cpu: 100m, memory: 128Mi }
        limits: { memory: 256Mi }
      volumeMounts:
        - { name: tmp, mountPath: /tmp }
  volumes:
    - { name: tmp, emptyDir: {} }
```

Also check: image by digest, liveness and readiness probes, no `hostNetwork`/`hostPID`/`hostPath`/`privileged`, secrets from a secret store rather than literal env values, and a namespace label `pod-security.kubernetes.io/enforce: restricted` where the cluster allows it. Add only the capabilities the app proves it needs (for example `NET_BIND_SERVICE` for ports under 1024, or move the port above 1024 instead).

## 4. Output

1. Findings table: Severity, File:line, Finding, Fix. **Critical**: secrets in the image, privileged or root with host access. **High**: root user, unpinned base, known critical CVEs with a fix available. **Medium**: no multi-stage, writable root filesystem, missing probes or limits. **Low**: size and hygiene.
2. The hardened Dockerfile and manifest (or diffs), with a comment on any choice that changes runtime behaviour, such as a read-only filesystem needing an `emptyDir` for `/tmp`.
3. How to verify: build, run as non-root, scan, and the expected image size change if you measured it.

## 5. Rules

- Do not push images, sign with real keys, or apply manifests without asking.
- Never print secrets found in a Dockerfile, image history or manifest; say where they are and that they must be rotated.
- Check that the hardened image still starts: a non-root user may need file ownership changes (`COPY --chown`) and writable paths.
