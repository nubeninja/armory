"""Tests for scripts/release.py. Run: python3 -m unittest discover -s scripts/tests"""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import release  # noqa: E402

REAL_ROOT = release.ROOT


class ReleaseTests(unittest.TestCase):
    """Each test works on a copy of the manifests and changelogs, never on the real repo."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(REAL_ROOT / ".claude-plugin", self.tmp / ".claude-plugin")
        for plugin in (REAL_ROOT / "plugins").iterdir():
            dest = self.tmp / "plugins" / plugin.name
            shutil.copytree(plugin / ".claude-plugin", dest / ".claude-plugin")
            if (plugin / "CHANGELOG.md").exists():
                shutil.copy(plugin / "CHANGELOG.md", dest / "CHANGELOG.md")
            for rel, _ in release.EXTRA_VERSION_FIELDS.get(plugin.name, []):
                (dest / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(plugin / rel, dest / rel)
            for f in list(plugin.glob("skills/*/SKILL.md")) + list(plugin.glob("skills/*/README.md")):
                (dest / f.relative_to(plugin)).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, dest / f.relative_to(plugin))
        self.patch = {"ROOT": self.tmp, "MARKETPLACE": self.tmp / ".claude-plugin" / "marketplace.json"}
        self.saved = {k: getattr(release, k) for k in self.patch}
        for k, v in self.patch.items():
            setattr(release, k, v)

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(release, k, v)
        shutil.rmtree(self.tmp)

    def run_cmd(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = release.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def entry(self, plugin: str) -> dict:
        return release.entry_for(release.load_marketplace(), plugin)

    def test_parse_tag(self):
        self.assertEqual(release.parse_tag("devops-pack-v0.2.0"), ("devops-pack", "0.2.0"))
        self.assertEqual(release.parse_tag("refs/tags/archwyn-v1.1.0-rc.2"), ("archwyn", "1.1.0-rc.2"))
        for bad in ("v1.0.0", "gitops-1.0.0", "gitops-v1.0", "gitops-v1.0.0-beta"):
            with self.assertRaises(ValueError, msg=bad):
                release.parse_tag(bad)

    def test_prerelease_sorts_before_release(self):
        order = ["1.0.0-alpha.1", "1.0.0-beta.1", "1.0.0-rc.1", "1.0.0", "1.0.1"]
        self.assertEqual(sorted(reversed(order), key=release.version_key), order)

    def test_current_repo_has_no_version_problems(self):
        for plugin in release.plugin_names():
            self.assertEqual(release.version_problems(plugin), [], plugin)

    def test_check_refuses_an_unpinned_plugin(self):
        code, _, err = self.run_cmd("check", f"gitops-v{release.plugin_version('gitops')}")
        self.assertEqual(code, 1)
        self.assertIn("must pin", err)

    def test_bump_sets_everything_and_check_passes(self):
        code, _, _ = self.run_cmd("bump", "gitops", "0.2.0")
        self.assertEqual(code, 0)
        self.assertEqual(release.plugin_version("gitops"), "0.2.0")
        self.assertEqual(self.entry("gitops")["version"], "0.2.0")
        self.assertEqual(self.entry("gitops")["source"], release.pinned_source("gitops", "0.2.0"))
        self.assertIn("## [0.2.0] - ", (self.tmp / "plugins/gitops/CHANGELOG.md").read_text())
        self.assertEqual(self.run_cmd("check", "gitops-v0.2.0")[0], 0)
        self.assertEqual(self.run_cmd("check", "gitops-v0.3.0")[0], 1)
        code, notes, _ = self.run_cmd("notes", "gitops-v0.2.0")
        self.assertEqual(code, 0)
        self.assertIn("/plugin install gitops@clan", notes)

    def test_bump_updates_extra_version_files(self):
        self.assertEqual(self.run_cmd("bump", "archwyn", "1.1.0-beta.1")[0], 0)
        self.assertEqual(set(release.extra_versions("archwyn").values()), {"1.1.0-beta.1"})
        self.assertIn("skills/archwyn/README.md", release.extra_versions("archwyn"))

    def test_bump_updates_every_skill_version(self):
        self.assertEqual(self.run_cmd("bump", "gitops", "0.2.0")[0], 0)
        skill = (self.tmp / "plugins/gitops/skills/gitops/SKILL.md").read_text()
        readme = (self.tmp / "plugins/gitops/skills/gitops/README.md").read_text()
        self.assertIn('version: "0.2.0"', skill)
        self.assertIn("**Version:** 0.2.0", readme)
        self.assertEqual(release.version_problems("gitops"), [])

    def test_bump_refuses_a_downgrade_and_a_bad_version(self):
        self.assertEqual(self.run_cmd("bump", "all-pack", "0.0.1")[0], 1)
        self.assertEqual(self.run_cmd("bump", "gitops", "1.0")[0], 1)
        self.assertEqual(self.run_cmd("bump", "no-such-plugin", "1.0.0")[0], 1)

    def test_stale_pin_is_reported(self):
        self.run_cmd("bump", "gitops", "0.2.0")
        manifest = self.tmp / "plugins/gitops/.claude-plugin/plugin.json"
        data = json.loads(manifest.read_text())
        data["version"] = "0.2.1"
        manifest.write_text(json.dumps(data))
        market = release.load_marketplace()
        release.entry_for(market, "gitops")["version"] = "0.2.1"
        release.MARKETPLACE.write_text(json.dumps(market))
        problems = release.version_problems("gitops")
        self.assertTrue(any("pins 'gitops-v0.2.0'" in p for p in problems), problems)

    def test_dependents(self):
        self.assertIn("all-pack", release.dependents("gitops"))
        self.assertIn("devops-pack", release.dependents("gitops"))


if __name__ == "__main__":
    unittest.main()
