# GitHub Actions hardening reference

Replace every `<PIN_SHA>` with the full commit SHA of the release you choose, looked up from the action's repository. Keep the version comment.

## Template: verify, build once, promote

```yaml
name: ci
on:
  pull_request:
  push:
    branches: [main]
    tags: ["v*"]
permissions: {}
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
jobs:
  verify:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@<PIN_SHA> # vX
        with:
          persist-credentials: false
      # set up the toolchain with caching keyed on the lockfile, then:
      - run: make lint test

  build:
    needs: verify
    if: github.event_name != 'pull_request'
    runs-on: ubuntu-latest
    timeout-minutes: 30
    permissions:
      contents: read
      packages: write
      id-token: write        # keyless signing / OIDC
      attestations: write
    outputs:
      digest: ${{ steps.push.outputs.digest }}
    steps:
      - uses: actions/checkout@<PIN_SHA> # vX
        with:
          persist-credentials: false
      # build and push the image, capture the digest in steps.push.outputs.digest,
      # generate an SBOM, sign the digest and attest provenance.

  deploy-production:
    needs: build
    if: startsWith(github.ref, 'refs/tags/v')
    runs-on: ubuntu-latest
    timeout-minutes: 20
    environment: production   # required reviewers set in repo settings
    permissions:
      contents: read
      id-token: write
    steps:
      # authenticate with OIDC, then deploy image@${{ needs.build.outputs.digest }}
      - run: echo "deploy ${{ needs.build.outputs.digest }}"
```

## OIDC trust, scoped to one repo and environment

- **AWS:** IAM role trusting `token.actions.githubusercontent.com`, with `aud` = `sts.amazonaws.com` and `sub` = `repo:<OWNER>/<REPO>:environment:production`. Use `aws-actions/configure-aws-credentials` with `role-to-assume`.
- **Azure:** federated credential on an app registration or user-assigned managed identity, subject `repo:<OWNER>/<REPO>:environment:production`. Use `azure/login` with client, tenant and subscription IDs (not secrets).
- **GCP:** Workload Identity Pool and provider with an attribute condition on `assertion.repository` and `assertion.environment`. Use `google-github-actions/auth` with `workload_identity_provider` and `service_account`.

## Script injection

Unsafe:
```yaml
- run: echo "${{ github.event.pull_request.title }}"
```
Safe:
```yaml
- env:
    TITLE: ${{ github.event.pull_request.title }}
  run: echo "$TITLE"
```

## Checklist

- [ ] `permissions: {}` at top, least privilege per job
- [ ] Third-party actions pinned to SHAs
- [ ] `persist-credentials: false` on checkout
- [ ] No `pull_request_target` running PR code
- [ ] No untrusted `${{ }}` in `run:`
- [ ] OIDC, no static cloud keys
- [ ] Timeouts and concurrency set
- [ ] Production behind an environment with reviewers
- [ ] Artifact built once and promoted by digest
- [ ] SBOM, signature and provenance on release artifacts
