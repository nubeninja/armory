---
tags: [threat-model]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Our platform team runs one shared EKS cluster for 12 product teams, one namespace per team. Teams deploy with a GitHub Actions workflow that uses a long-lived kubeconfig stored as a repo secret. We have no NetworkPolicies yet, and some teams run pods as root. Images come from Docker Hub and our private ECR. Can you threat model the platform and tell us the top risks?
