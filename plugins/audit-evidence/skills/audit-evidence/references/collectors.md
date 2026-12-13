# Collectors by control area

Read-only commands and where they fit. Replace `<owner>`, `<repo>`, dates and IDs. Run only tools and credentials that already exist on the machine. Page through results: `gh api` with `--paginate` can stop after one page, so prefer `per_page=100&page=N` loops for complete populations.

## Change management (SOC 2 CC8.1, ISO A.8.32, A.8.4)

| Evidence | Command |
|---|---|
| Branch protection or rulesets on the default branch | `gh api repos/<owner>/<repo>/branches/main/protection` and `gh api repos/<owner>/<repo>/rulesets` |
| Population of merged PRs in the period | `gh api -X GET search/issues -f q='repo:<owner>/<repo> is:pr is:merged merged:2026-01-01..2026-06-30' -f per_page=100 -f page=1` |
| Approvals per PR | `gh api repos/<owner>/<repo>/pulls/<n>/reviews` (keep `user.login`, `state`, `submitted_at`) |
| Direct pushes to the default branch | Compare commits on `main` in the period with merge commits of PRs: `git log --first-parent main --since=... --until=... --format='%H %an %cI %s'` |
| Deploy approvals | `gh api repos/<owner>/<repo>/environments` and deployment reviews: `gh api repos/<owner>/<repo>/actions/runs?created=2026-01-01..2026-06-30` |
| Code owners | Copy of `CODEOWNERS` at period end with its commit SHA |

## Logical access and MFA (CC6.1 to CC6.3, A.5.15 to A.5.18, A.8.2, A.8.5)

| Evidence | Command |
|---|---|
| AWS IAM users, keys, MFA, last use | `aws iam generate-credential-report` then `aws iam get-credential-report --query Content --output text \| base64 -d` (the first call only builds a report; it changes no access) |
| AWS account summary (root MFA) | `aws iam get-account-summary` |
| AWS Identity Center assignments | `aws sso-admin list-account-assignments ...` per permission set |
| Azure role assignments | `az role assignment list --all` |
| GCP IAM policy | `gcloud projects get-iam-policy <project>` |
| GitHub org members, 2FA and outside collaborators | `gh api orgs/<org>/members?filter=2fa_disabled`, `gh api orgs/<org>/outside_collaborators` |
| IdP MFA enforcement | Export from the IdP admin console (Google Workspace, Entra ID, Okta); ask the user if no CLI access |

Access reviews and leaver removals usually live in tickets or HR systems: list them in `MISSING.md` if not reachable.

## Logging and monitoring (CC7.2, CC7.3, A.8.15, A.8.16)

| Evidence | Command |
|---|---|
| CloudTrail trails, multi-region, log validation | `aws cloudtrail describe-trails` and `aws cloudtrail get-trail-status --name <trail>` |
| Log retention | `aws logs describe-log-groups --query 'logGroups[].[logGroupName,retentionInDays]'` |
| GuardDuty or Security Hub enabled | `aws guardduty list-detectors`, `aws securityhub describe-hub` |
| Azure diagnostic settings | `az monitor diagnostic-settings list --resource <id>` |
| GCP log sinks | `gcloud logging sinks list` |
| Alert rules | Export from the monitoring tool, or the IaC that defines them, with commit SHA |

## Vulnerability and configuration management (CC7.1, A.8.8, A.8.9)

| Evidence | Command |
|---|---|
| Dependabot alerts and fix times | `gh api repos/<owner>/<repo>/dependabot/alerts?state=fixed&per_page=100` |
| Code scanning alerts | `gh api repos/<owner>/<repo>/code-scanning/alerts?per_page=100` |
| Scanning in CI | Workflow files with scan steps, and run history: `gh api repos/<owner>/<repo>/actions/runs?per_page=100` |
| Security Hub findings | `aws securityhub get-findings --filters ...` (summarise by severity and age) |

## Backup, recovery and encryption (A1.2, A1.3, CC6.1, A.8.13, A.8.24)

| Evidence | Command |
|---|---|
| RDS backups and retention | `aws rds describe-db-instances --query 'DBInstances[].[DBInstanceIdentifier,BackupRetentionPeriod,StorageEncrypted,DeletionProtection]'` |
| Snapshots in the period | `aws rds describe-db-snapshots --snapshot-type automated` |
| AWS Backup plans and jobs | `aws backup list-backup-plans`, `aws backup list-backup-jobs --by-created-after ...` |
| Restore tests | Ticket or runbook record with date, outcome and time to restore; ask the user |
| S3 encryption and public access block | `aws s3api get-bucket-encryption --bucket <b>`, `aws s3api get-public-access-block --bucket <b>` |
| KMS rotation | `aws kms get-key-rotation-status --key-id <id>` |

## Incident response (CC7.4, CC7.5, A.5.24 to A.5.28)

Incident tickets, post-incident reviews and the IR plan with its last review date. These usually come from the ticketing tool or wiki: list them in `MISSING.md` with the exact export the auditor needs.
