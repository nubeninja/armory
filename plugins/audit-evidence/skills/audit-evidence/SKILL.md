---
name: audit-evidence
description: Collects SOC 2 and ISO 27001 audit evidence with read-only commands (change approvals, access and MFA, logging, vulnerabilities, backups, encryption), filed by control with command, timestamp and hash, plus an index. Use when the user needs to gather or refresh audit evidence, answer an auditor's request list, or sample changes for a period.
argument-hint: "[framework and period, e.g. 'soc2 2026-01-01..2026-06-30'] [controls or areas]"
metadata:
  version: "0.1.0"
  role: compliance
  lifecycle: run
---

# Audit evidence

Produce evidence an auditor can trust: system-generated, complete for the period, traceable to the command that produced it, and unchanged after collection. Never invent, backdate or "tidy up" evidence. A clearly recorded gap is better than a weak artefact.

## 1. Agree the request

1. Framework and controls: take them from a compliance-gap register, the auditor's request list (PBC list), or the user. Use exact IDs (`CC8.1`, `A.8.32`).
2. Period: for SOC 2 Type 2 the observation window (for example `2026-01-01..2026-06-30`); for ISO the audit date and any period the auditor names. Point-in-time evidence must still show its capture time.
3. Systems in scope: GitHub org and repos, cloud accounts or subscriptions, IdP, ticketing.
4. Confirm the user's credentials are read-only or that you will only run read commands. Never ask for secrets to be pasted into the chat.
5. If you cannot run commands in this session, give the exact commands for the user to run and offer to index the output files they return.

## 2. Folder layout

Write under `evidence/<framework>-<period>/` (ask before writing anywhere else, and suggest adding the folder to `.gitignore` if the repo is shared, since evidence can hold personal data):

```
evidence/soc2-2026H1/
  INDEX.md
  CC8.1/2026-07-02_github_merged-prs-with-reviews.json
  CC8.1/2026-07-02_github_branch-protection-main.json
  CC6.1/2026-07-02_aws_iam-credential-report.csv
  MISSING.md
```

File names: `<YYYY-MM-DD>_<source>_<what>.<ext>`. Keep the raw export (JSON, CSV) and, where it helps the auditor, a short Markdown summary next to it.

## 3. Collect

Load `references/collectors.md` for commands by control area. For every item:

1. Run read-only commands only. Do not change settings to make evidence look better during collection.
2. Record the exact command or query, the account or repo, the UTC timestamp, and who ran it (the user's identity, not yours).
3. Cover the whole population for the period first (for example every merged PR to the default branch), then draw samples if the auditor asks. See `references/sampling.md`.
4. Redact secrets, tokens and personal data that the control does not need (keep user IDs or roles where the control needs them; mask emails if the control does not).
5. Hash each file with SHA-256 after redaction and never edit it afterwards; re-collect instead.

## 4. Index

`INDEX.md` has one row per artefact:

| Control | Artefact | Source and command | Collected (UTC) | Period covered | SHA-256 | Notes |
|---|---|---|---|---|---|---|

`MISSING.md` lists every requested item you could not collect, why (no access, not automated, control not operating), and what the user must provide (for example HR leaver records, training completion export, signed policy PDFs). Flag exceptions you notice while collecting, such as merges without approval or leavers with active accounts: the auditor will find them anyway, and the user should know first.

## 5. Summary for the user

End with: items collected per control, exceptions found (with counts and examples), missing items with owners, and what to re-collect at period end. Hand exceptions back to compliance-gap or the control owner for remediation.

## 6. Rules

- Read-only, always. If a command would change state (for example enabling a log to capture it), stop and propose it instead.
- Never fabricate, backdate or alter evidence, and never generate records for activity that did not happen.
- Never print secrets; if you find one in an export, redact it in the file and tell the user it must be rotated.
- Personal data stays minimal and stays out of the chat. Show counts and IDs, not names, unless the user asks.
