# Nubeninja Armory

Claude skills for cloud architecture, diagrams, DevOps, platform and security work, in one plugin marketplace.

## Install

Add the marketplace once in Claude Code:

```
/plugin marketplace add nubeninja/armory
```

Then install the plugins you want:

```
/plugin install archwyn@armory
/plugin install archsmith@armory
```

## What's in the armory

| Plugin | What it does | Docs |
|---|---|---|
| **archwyn** | Principal cloud and enterprise architect. Design, review, migration, FinOps, IaC, documents and editable PowerPoint decks for AWS, Azure, GCP, hybrid and Kubernetes. | [plugins/archwyn](plugins/archwyn) |
| **archsmith** | Reads your Terraform, Helm values and workflows, then builds draw.io diagrams with official AWS shapes, with overview and slide tabs. | [plugins/archsmith](plugins/archsmith) |

archwyn hands draw.io diagrams to archsmith, so the two work best installed together.

More plugins are planned for DevOps, platform engineering and security.

## Moving from the old repos

archsmith and archwyn used to live in their own repos, each with its own `nubeninja` marketplace. If you installed from there:

```
/plugin marketplace remove nubeninja
/plugin marketplace add nubeninja/armory
/plugin install archsmith@armory
```

Both plugins keep their full git history under `plugins/`.

## Repo layout

```
.claude-plugin/marketplace.json   # one marketplace, one entry per plugin
plugins/<name>/                   # each plugin is self-contained
  .claude-plugin/plugin.json
  skills/ commands/ agents/ ...
.github/workflows/                # ci-<name>.yml per plugin, shared security.yml
```

## Adding a plugin

1. Create `plugins/<name>/` with `.claude-plugin/plugin.json` and its `skills/`, `commands/` or `agents/`.
2. Add an entry to `.claude-plugin/marketplace.json` with `"source": "./plugins/<name>"` and the same version as `plugin.json`.
3. If it has tests, add `.github/workflows/ci-<name>.yml`, scoped to `plugins/<name>/**`.

## License

Apache-2.0. See [LICENSE](LICENSE).
