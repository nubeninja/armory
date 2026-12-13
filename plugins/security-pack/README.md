# security-pack

Bundle for security engineers and the developers who work with them. Installing it installs these skill plugins from the armory marketplace:

| Plugin | What it adds |
|---|---|
| [threat-model](../threat-model) | Threat models with data flow diagrams, STRIDE and LINDDUN threats, ratings and evidenced mitigations |
| [appsec-review](../appsec-review) | Secure code review against OWASP Top 10:2025, ASVS 5.0 and the API Security Top 10 |

```
/plugin marketplace add nubeninja/armory
/plugin install security-pack@armory
```

Coming next: supply-chain-audit, secrets-hygiene, cloud-posture and k8s-security. The bundle has no skills or commands of its own. Each member keeps its own command and version. Uninstalling the bundle leaves the members installed; remove them with `/plugin uninstall <name>@armory` or `claude plugin prune`.
