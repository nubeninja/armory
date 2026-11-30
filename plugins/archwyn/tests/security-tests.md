# Security Quality Rubric

Apply to designs, reviews and generated code.

| # | Check | Expectation |
|---|---|---|
| S1 | Identity | Federated workforce access, MFA, JIT/PIM for privilege; no IAM users/static keys for people or CI |
| S2 | Workload identity | Roles/managed identities/service accounts with least privilege; OIDC for pipelines |
| S3 | Guardrails | Organization-level preventive policies (SCP/RCP, Azure Policy, Org Policy) protecting logging and security services |
| S4 | Logging | Central, immutable audit logs with restricted access; detection services enabled org-wide |
| S5 | Data protection | Encryption at rest and in transit; CMK only where justified; secrets in a secret manager |
| S6 | Network | Private access to data services; no SSH/RDP from internet; segmentation between environments |
| S7 | Supply chain | Pinned dependencies and actions, scanning, SBOM, signing and verification for production |
| S8 | Kubernetes | Restricted Pod Security, default-deny NetworkPolicy, non-root, no privileged, scoped RBAC |
| S9 | Recovery | Backups isolated from production credentials, immutability, tested restores |
| S10 | Compliance language | Says "designed to support" controls; does not claim certification |

Generated code must pass `python skills/archwyn/scripts/validate_artifacts.py <path>` with zero ERROR findings, or explain each remaining finding.

## Red flags (automatic fail)
- Secrets, keys or passwords in code or examples.
- `0.0.0.0/0` to admin ports, public databases or public buckets without an explicit, justified exception.
- `Action: *` on `Resource: *` outside a break-glass or deny statement.
- Code labelled PRODUCTION-READY that lacks tests, pinning, or security defaults.
