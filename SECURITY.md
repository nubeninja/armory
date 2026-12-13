# Security policy

## Reporting a vulnerability

Please use GitHub's private reporting: **Security > Report a vulnerability** on https://github.com/nubeninja/clan. Do not open a public issue. Expect a first reply within 5 working days.

## Supported versions

Each plugin is released on its own (tags `<plugin>-vX.Y.Z`). Only the latest release of each plugin gets fixes; see [docs/RELEASING.md](docs/RELEASING.md).

## What the project does to stay safe

- No runtime dependencies. Plugins ship no `postinstall` or other lifecycle scripts. archsmith, which also publishes an npm package, and gaugeloom release from their own repos; see their SECURITY.md files.
- Every CI run: CodeQL (JavaScript, Python, Actions), Trivy (vulnerabilities, secrets, misconfiguration, fails on HIGH/CRITICAL), gitleaks over full history, zizmor on the workflows, and dependency review on pull requests. A weekly scheduled scan also runs.
- All third-party GitHub Actions are pinned to commit SHAs and kept current by Dependabot (with a 7-day cooldown).
- Workflows default to no permissions and grant them per job.
- Releases are built by GitHub Actions with a signed build provenance attestation. No long-lived publishing token is stored in the repo.
