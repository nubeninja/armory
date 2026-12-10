---
tags: [appsec-review]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Can you check our Django document upload feature for security issues? What it does:

- `upload_view` saves the file to `os.path.join(settings.MEDIA_ROOT, request.POST['folder'], f.name)`.
- After saving, if the file ends in `.yml` it is parsed with `yaml.load(open(path))` to read metadata.
- The listing view uses `Document.objects.filter(owner=request.user, folder=request.GET['folder'])`.
- The view is decorated with `@login_required`.
