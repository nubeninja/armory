# Evidence sources

Read-only ways to find evidence. Run only commands whose tools and credentials are already present, and never change configuration.

## Repository and CI

| What | How |
|---|---|
| Branch protection and required reviews | `gh api repos/<owner>/<repo>/branches/<branch>/protection`, or rulesets: `gh api repos/<owner>/<repo>/rulesets` |
| Merged PRs without approval (sample) | `gh api 'repos/<owner>/<repo>/pulls?state=closed&per_page=100'` then each PR's `/reviews` |
| Code owners | `CODEOWNERS`, `.github/CODEOWNERS`, `docs/CODEOWNERS` |
| Security scanning in CI | `.github/workflows/*.yml`, `.gitlab-ci.yml`: look for SAST, dependency, secret and image scans |
| Dependency updates | `.github/dependabot.yml`, `renovate.json` |
| Deploy approvals | GitHub environments with required reviewers, GitLab protected environments |

## Terraform and OpenTofu (grep patterns)

| Control area | Look for |
|---|---|
| Encryption at rest | `storage_encrypted`, `kms_key_id`, `server_side_encryption_configuration`, `encryption_configuration` |
| Public exposure | `publicly_accessible = true`, `0.0.0.0/0`, `block_public_acls`, `acl = "public-read"` |
| Logging | `aws_cloudtrail`, `is_multi_region_trail`, `enable_log_file_validation`, `aws_flow_log`, `log_analytics`, `google_logging_project_sink` |
| Backups | `backup_retention_period`, `aws_backup_plan`, `point_in_time_recovery`, `deletion_protection` |
| Key rotation | `enable_key_rotation`, `rotation_period` |
| MFA and identity | IAM policies with `aws:MultiFactorAuthPresent`, IdP or SSO modules |

## Cloud (read-only, only if credentials are already configured)

- AWS: `aws securityhub get-findings` (filtered), `aws cloudtrail describe-trails`, `aws iam get-account-summary`, `aws configservice describe-compliance-by-config-rule`.
- Azure: `az security assessment list`, `az monitor diagnostic-settings list`.
- GCP: `gcloud scc findings list`, `gcloud logging sinks list`.

## Documents

Policies and procedures usually live in `docs/`, `policies/`, `security/`, a wiki export or a GRC tool. Ask for the list if none are in the repo, and record each document's owner, approval date and review date.
