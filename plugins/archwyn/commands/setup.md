---
description: Check and configure Archwyn after install (Python packages, archsmith companion, optional tools)
argument-hint: "[check|install-deps]"
---

Set up Archwyn on this machine. Arguments: $ARGUMENTS

1. Run the checks and report each as found or missing, in one short list:
   - `python3 --version` (3.9 or newer is needed for the scripts).
   - `python3 -c "import pptx, yaml"` (python-pptx builds the editable decks, PyYAML reads diagram models). `defusedxml` is optional.
   - Whether the archsmith skill is installed (draw.io diagrams). If it is not, show: `/plugin marketplace add nubeninja/archsmith`, then `/plugin install archsmith@nubeninja`.
   - Optional tools, found or missing: `soffice` (render decks to check layout), `mmdc` (render Mermaid), `terraform`, `tflint`, `checkov`, `kubeconform`, `actionlint`. Say these are optional and only used for deeper validation.
2. If a Python package is missing, ask before installing. Offer `python3 -m pip install -r requirements.txt` run from the Archwyn plugin folder (`${CLAUDE_PLUGIN_ROOT}`), preferably inside a virtual environment. With the argument `install-deps`, install after the user agrees. Do not install anything else.
3. Print a short summary: what is ready, what is missing, and the commands now available: `/archwyn:design`, `/archwyn:review`, `/archwyn:deck`, `/archwyn:diagram`. Say that the skill also starts on its own when the user describes cloud architecture work.

Do not run git commands. Do not delete files. Do not change any settings.
