# Sample outputs

These folders show what Archwyn produces when you give it a typical brief. They exist so you can see the result before you install anything. They are not part of the installed skill (the skill lives in `skills/archwyn/`), and they are not a starter kit.

- Every client, name and number is fictional. No prices are quoted.
- Sample code is labelled `EXAMPLE` or `PROTOTYPE`. Do not deploy it as is; it needs your naming, networking, versions and review.
- Each folder holds the written design (`README.md`), the diagrams generated from one model (Mermaid, PlantUML, Structurizr, draw.io) and, where it fits, sample IaC, manifests or pipelines.
- For real draw.io work, use the archsmith skill; the `.drawio` files here come from the bundled fallback generator.

| Sample | Brief it answers | Start here |
|---|---|---|
| AWS landing zone | Enterprise AWS landing zone with Control Tower, Organizations, central networking, Security Hub, GuardDuty and Terraform | [aws-landing-zone](aws-landing-zone/README.md) |
| Azure landing zone | Management groups, subscriptions, Azure Policy, Entra ID and hub-spoke networking | [azure-landing-zone](azure-landing-zone/README.md) |
| Google Cloud foundation | Organization, folders, projects, Shared VPC and centralized security | [gcp-landing-zone](gcp-landing-zone/README.md) |
| Hybrid connectivity | VMware data center to AWS and Azure | [hybrid-cloud](hybrid-cloud/README.md) |
| Multi-team EKS platform | Production Kubernetes platform for several teams and environments | [kubernetes-platform](kubernetes-platform/README.md) |
| Secure CI/CD | GitLab, Terraform, Kubernetes, GitOps and security scanning | [enterprise-devsecops](enterprise-devsecops/README.md) |
| Archwyn vs plain Claude | Four prompts run both ways, with scores, excerpts and deck screenshots | [comparison](comparison/README.md) |
