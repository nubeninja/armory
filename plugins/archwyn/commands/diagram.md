---
description: Draw an architecture diagram (draw.io through archsmith, or Mermaid for text diagrams)
argument-hint: "[what to draw, e.g. landing zone, network, EKS] [output path]"
---

Follow the diagrams section of the archwyn skill. For a draw.io file, an AWS reference-style diagram, slide tabs, or a diagram drawn from the repo's IaC, use the archsmith skill (`/archsmith:diagram`) and pass it the scope and agreed decisions. For Mermaid, PlantUML or Structurizr output, produce the text diagram here and validate it.

Request: $ARGUMENTS

If archsmith is not installed, tell the user how to install it (`/plugin marketplace add nubeninja/archsmith`, then `/plugin install archsmith@nubeninja`) and fall back to Mermaid.
