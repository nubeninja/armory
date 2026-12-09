# devops-pack

Bundle for DevOps and platform engineers. Installing it installs these skill plugins from the armory marketplace:

| Plugin | What it adds |
|---|---|
| [cicd-pipeline](../cicd-pipeline) | Design, write and review secure CI/CD pipelines (GitHub Actions, GitLab CI, Azure Pipelines) |
| [terraform-review](../terraform-review) | Review Terraform and OpenTofu code and plans before apply |
| [gitops](../gitops) | Design, review and debug Argo CD and Flux delivery |
| [container-hardening](../container-hardening) | Harden Dockerfiles, images and Kubernetes pod specs |

```
/plugin marketplace add nubeninja/armory
/plugin install devops-pack@armory
```

The bundle has no skills or commands of its own. Each member keeps its own command and version. Uninstalling the bundle leaves the members installed; remove them with `/plugin uninstall <name>@armory` or `claude plugin prune`.
