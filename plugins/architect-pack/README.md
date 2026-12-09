# architect-pack

Bundle for architects. Installing it installs these skill plugins from the armory marketplace:

| Plugin | What it adds |
|---|---|
| [archwyn](../archwyn) | Principal cloud and enterprise architect: design, review, migration, FinOps, IaC, documents and decks |
| [archsmith](../archsmith) | draw.io AWS architecture and CI/CD diagrams from your IaC |

```
/plugin marketplace add nubeninja/armory
/plugin install architect-pack@armory
```

The bundle has no skills or commands of its own. Each member keeps its own commands (`/archwyn:design`, `/archsmith:diagram` and so on) and its own version. Uninstalling the bundle leaves the members installed; remove them with `/plugin uninstall <name>@armory` or `claude plugin prune`.
