---
tags: [container-hardening]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Review this Kubernetes Deployment before it goes to production. Summary of the spec: image `registry.example.com/worker:latest`; the container runs as root with `privileged: true`; it mounts the host's `/var/run/docker.sock` through a hostPath volume to build images; there are no resource requests or limits; the service account token is automounted, although the app never calls the Kubernetes API.
