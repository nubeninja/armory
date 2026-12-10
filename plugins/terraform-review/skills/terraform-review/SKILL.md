---
name: terraform-review
description: Reviews Terraform and OpenTofu code, modules and plan output before apply, for blast radius, destroys and replacements, state safety, IAM and network exposure, secrets, version pinning and module design. Use when the user asks to review a Terraform or OpenTofu change, PR, module or plan, asks whether a plan is safe to apply, or wants IaC checked for security or best practice.
argument-hint: "[path to module or plan.json] [focus, e.g. security, plan, module]"
metadata:
  version: "0.1.0"
  version: "0.1.0"
  role: devops
  lifecycle: build
---

# Terraform review

Give a reviewer's verdict on Terraform or OpenTofu: is this safe to apply, and what must change first. Base every finding on the files or plan, with a file and line or resource address.

## 1. Scope

1. Work out what you are reviewing: a module, a root configuration, a PR diff (`git diff <base>...HEAD -- '*.tf' '*.tfvars' '*.hcl'`), or a plan.
2. Detect the tool and versions: `required_version`, `required_providers`, `.terraform.lock.hcl`, `terragrunt.hcl`, `.tofu` files. Use `tofu` for OpenTofu repos.
3. Note the backend and environment (from backend blocks, `*.tfvars`, workspace names). Production changes get the strictest review.

## 2. Run the toolchain (read-only)

Run what is installed and report what was missing. These do not touch real infrastructure:

```bash
terraform fmt -check -recursive
terraform init -backend=false && terraform validate
tflint --recursive
trivy config .        # or: checkov -d .
```

Never run `apply`, `destroy`, `import`, `state rm`, `state mv`, `force-unlock` or `taint`. Run `plan` only if the user asks and credentials are already configured, and never with `-auto-approve`.

## 3. Read the plan if there is one

Prefer the JSON form: `terraform show -json plan.out > plan.json`. Then summarise:

- Count of create, update, **replace** (`["delete","create"]` or `["create","delete"]`) and **delete** actions.
- Every delete and replace, by address, with the attribute that forces it (`replace_paths`) and whether the resource holds data (databases, buckets, volumes, KMS keys, DNS zones).
- Changes to IAM, security groups, network ACLs, public access settings and encryption.
- Anything changing outside the intended scope of the PR.

A delete or replace of a stateful resource is **Critical** unless the user confirms it is intended and backed up.

## 4. Review checklist

| Area | Look for |
|---|---|
| Blast radius | One state holding unrelated systems; prod and non-prod in one state; changes touching shared networking or identity |
| Destroy safety | `prevent_destroy` on stateful resources; `create_before_destroy` where replacement causes downtime; `moved` blocks for renames instead of destroy and create; `removed` blocks for intentional deletes |
| State | Remote backend with locking and encryption; no local state committed; no secrets in outputs without `sensitive = true` |
| Secrets | Hard-coded keys, passwords or tokens in `.tf` or `.tfvars`; secrets passed as plain variables instead of read from a secret store; `sensitive` on secret variables and outputs |
| IAM | Wildcard actions or resources, `*:*` admin, trust policies open to any principal, missing conditions |
| Network | `0.0.0.0/0` or `::/0` on admin ports, public databases and buckets, missing private endpoints |
| Encryption and logging | Encryption at rest with customer-managed keys where policy requires; access logs and flow logs |
| Versions | `required_version` and provider constraints set; lockfile committed; modules pinned to a version or commit, never a branch |
| Module design | Inputs typed and validated; sensible defaults; `for_each` over `count` for keyed sets; no provider blocks inside reusable modules; curated outputs |
| Cost and drift | Large or always-on resources; resources likely to drift (manual edits); missing tags required for ownership and cost |

## 5. Report

Lead with a verdict: **Safe to apply**, **Apply after fixes**, or **Do not apply**. Then:

| Severity | Location (file:line or address) | Finding | Fix |
|---|---|---|---|

Severity: **Critical** (data loss, public exposure, secret leak, admin access), **High** (missing locking or encryption, unpinned modules, wide IAM), **Medium** (missing `prevent_destroy`, weak validation, missing tags), **Low** (style and structure). Give corrected HCL for every Critical and High finding. End with what you could not check (for example "no plan provided, so replacements were not assessed").

## 6. Rules

- Read-only by default. Do not change state, infrastructure or remote backends.
- Never print secret values you find; say where they are and that they must be rotated.
- Say when a check depends on the provider version, and verify provider behaviour in the provider's documentation rather than from memory.

See `references/plan-triage.md` for jq queries that pull deletes, replacements and IAM changes out of `plan.json`.
