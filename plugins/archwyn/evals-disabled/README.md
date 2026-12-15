# Disabled eval cases

These cases are parked, not removed. The model already scores 1.0 on them without the plugin, so they cost tokens without showing the plugin's value. `claude plugin eval` and `check_repo.py` only scan `evals/`, so nothing here runs.

To re-enable a case, move its folder back: `git mv evals-disabled/<case> evals/<case>`.
