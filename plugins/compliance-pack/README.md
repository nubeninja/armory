# compliance-pack

Bundle for compliance, GRC and platform teams preparing for audits. Installing it installs these skill plugins from the armory marketplace:

| Plugin | What it adds |
|---|---|
| [compliance-gap](../compliance-gap) | SOC 2 and ISO 27001:2022 gap analysis, control crosswalk and remediation plan |
| [audit-evidence](../audit-evidence) | Read-only audit evidence collection, filed by control with an index and hashes |

```
/plugin marketplace add nubeninja/armory
/plugin install compliance-pack@armory
```

Coming next: PCI DSS, HIPAA, NIST CSF 2.0, CIS Controls and GDPR in compliance-gap, then policy-writer, security-questionnaire and ai-governance. The bundle has no skills or commands of its own. Uninstalling the bundle leaves the members installed; remove them with `/plugin uninstall <name>@armory` or `claude plugin prune`.
