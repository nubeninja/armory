"""Tests for scripts/ci_plan.py. Run: python3 -m unittest discover -s scripts/tests"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ci_plan  # noqa: E402


def sh(cwd: Path, *args: str) -> str:
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


class CiPlanTests(unittest.TestCase):
    """Each test builds a throwaway git repo with three plugins."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        sh(self.tmp, "git", "init", "-q", "-b", "main")
        sh(self.tmp, "git", "config", "user.email", "ci@example.invalid")
        sh(self.tmp, "git", "config", "user.name", "ci")
        sh(self.tmp, "git", "config", "commit.gpgsign", "false")
        market = {"name": "clan", "plugins": [{"name": n, "source": f"./plugins/{n}", "version": "0.1.0"} for n in ("a", "b", "c")]}
        self.write(".claude-plugin/marketplace.json", json.dumps(market, indent=2))
        for n in ("a", "b", "c"):
            self.write(f"plugins/{n}/README.md", n)
        self.write("scripts/check_repo.py", "")
        self.base = self.commit("base")
        self.saved = ci_plan.ROOT
        ci_plan.ROOT = self.tmp

    def tearDown(self):
        ci_plan.ROOT = self.saved
        shutil.rmtree(self.tmp)

    def write(self, rel: str, text: str) -> None:
        (self.tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.tmp / rel).write_text(text)

    def commit(self, msg: str) -> str:
        sh(self.tmp, "git", "add", "-A")
        sh(self.tmp, "git", "commit", "-q", "--allow-empty", "-m", msg)
        return sh(self.tmp, "git", "rev-parse", "HEAD")

    def test_plugin_folder_change_plans_only_that_plugin(self):
        self.write("plugins/b/README.md", "changed")
        self.commit("b")
        self.assertEqual(ci_plan.plan(self.base), ["b"])

    def test_marketplace_change_plans_only_the_changed_entry(self):
        market = json.loads((self.tmp / ".claude-plugin/marketplace.json").read_text())
        market["plugins"][2]["version"] = "0.2.0"
        self.write(".claude-plugin/marketplace.json", json.dumps(market, indent=2))
        self.commit("bump c")
        self.assertEqual(ci_plan.plan(self.base), ["c"])

    def test_shared_change_plans_everything(self):
        self.write("scripts/check_repo.py", "# changed")
        self.commit("shared")
        self.assertEqual(ci_plan.plan(self.base), ["a", "b", "c"])

    def test_docs_only_change_plans_nothing(self):
        self.write("docs/RELEASING.md", "docs")
        self.commit("docs")
        self.assertEqual(ci_plan.plan(self.base), [])

    def test_unknown_or_zero_base_plans_everything(self):
        self.assertEqual(ci_plan.plan("0" * 40), ["a", "b", "c"])
        self.assertEqual(ci_plan.plan("deadbeef"), ["a", "b", "c"])
        self.assertEqual(ci_plan.plan(""), ["a", "b", "c"])


if __name__ == "__main__":
    unittest.main()
