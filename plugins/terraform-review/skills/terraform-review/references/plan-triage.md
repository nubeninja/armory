# Plan triage with jq

Create the JSON plan without applying anything:

```bash
terraform plan -out=plan.out      # or: tofu plan -out=plan.out
terraform show -json plan.out > plan.json
```

## Action summary

```bash
jq -r '[.resource_changes[] | .change.actions | join(",")] | group_by(.) | map("\(.[0]): \(length)") | .[]' plan.json
```

## Deletes and replacements

```bash
jq -r '.resource_changes[]
  | select(.change.actions | index("delete"))
  | "\(.change.actions | join(",")) \(.address) replace_paths=\(.change.replace_paths // [] | tostring)"' plan.json
```

## IAM, security group and policy changes

```bash
jq -r '.resource_changes[]
  | select(.type | test("iam|policy|security_group|firewall|network_security|role_assignment"))
  | select(.change.actions != ["no-op"])
  | "\(.change.actions | join(",")) \(.address)"' plan.json
```

## Resources likely to hold data

```bash
jq -r '.resource_changes[]
  | select(.type | test("db_instance|rds|database|sql|bucket|storage_account|volume|disk|kms|key_vault|dynamodb|elasticache|redis|dns_zone|route53_zone"))
  | select(.change.actions | index("delete"))
  | "STATEFUL \(.change.actions | join(",")) \(.address)"' plan.json
```

## Sensitive outputs

```bash
jq -r '.planned_values.outputs // {} | to_entries[] | select(.value.sensitive | not) | .key' plan.json
```
Check whether any of the listed outputs carries a secret.
