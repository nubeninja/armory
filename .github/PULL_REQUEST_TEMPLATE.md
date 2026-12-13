## What and why

<!-- One or two sentences. Link the issue: Closes #123 -->

## Checklist

- [ ] `python3 scripts/check_repo.py` and `claude plugin validate .` pass
- [ ] `claude plugin validate plugins/<name>` passes for each plugin changed, and its tests pass (see CLAUDE.md)
- [ ] A line under `## [Unreleased]` in each changed plugin's `CHANGELOG.md` (root `CHANGELOG.md` for marketplace-wide changes)
- [ ] No hand edits to versions or marketplace `source` pins (only `scripts/release.py bump` changes them, in a release PR)
- [ ] New skills and commands are in the root README tables, and new plugins are in `all-pack` and their role bundle
- [ ] Eval cases added or updated for changed skill behaviour
- [ ] No secrets, account IDs or real hostnames in examples, evals or docs

<!-- Release PRs: title "release(<plugin>): vX.Y.Z", and tag main right after the merge (docs/RELEASING.md). -->
