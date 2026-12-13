"""Tests for scripts/sync_external.py (no network: tags and manifests are faked)."""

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
import sync_external  # noqa: E402

CHANGELOG = """# Changelog

## [Unreleased]

### Added

- Something.

## 2026-12-13

- Older.
"""


class SyncExternalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / ".claude-plugin").mkdir()
        self.market = self.tmp / ".claude-plugin" / "marketplace.json"
        self.market.write_text(json.dumps({"name": "clan", "plugins": [
            {"name": "gl", "source": {"source": "github", "repo": "o/gl", "ref": "v0.1.0-beta.2"}, "version": "0.1.0-beta.2"},
            {"name": "st", "source": {"source": "github", "repo": "o/st", "ref": "v1.0.0"}, "version": "1.0.0"},
        ]}))
        (self.tmp / "CHANGELOG.md").write_text(CHANGELOG)
        self.saved = (release.MARKETPLACE, sync_external.CHANGELOG, sync_external.remote_tags, sync_external.remote_manifest)
        release.MARKETPLACE = self.market
        sync_external.CHANGELOG = self.tmp / "CHANGELOG.md"
        self.tags = {"o/gl": ["v0.1", "v0.1.0-beta.1", "v0.1.0-beta.2", "v0.1.0"], "o/st": ["v1.0.0", "v1.1.0-rc.1"]}
        sync_external.remote_tags = lambda repo: self.tags[repo]
        sync_external.remote_manifest = lambda repo, ref: {"version": ref[1:]}

    def tearDown(self):
        release.MARKETPLACE, sync_external.CHANGELOG, sync_external.remote_tags, sync_external.remote_manifest = self.saved
        shutil.rmtree(self.tmp)

    def run_sync(self, *argv):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return sync_external.main(list(argv))

    def entries(self):
        return {p["name"]: p for p in json.loads(self.market.read_text())["plugins"]}

    def test_check_reports_without_writing(self):
        before = self.market.read_text()
        self.assertEqual(self.run_sync("--check"), 1)
        self.assertEqual(self.market.read_text(), before)

    def test_sync_moves_prerelease_to_newer_release_and_ignores_rc_for_stable(self):
        self.assertEqual(self.run_sync(), 0)
        e = self.entries()
        self.assertEqual(e["gl"]["source"]["ref"], "v0.1.0")
        self.assertEqual(e["gl"]["version"], "0.1.0")
        self.assertEqual(e["st"]["source"]["ref"], "v1.0.0")  # v1.1.0-rc.1 is a pre-release
        log = (self.tmp / "CHANGELOG.md").read_text()
        unreleased = log.split("## 2026-12-13")[0]
        self.assertIn("### External plugins", unreleased)
        self.assertIn("gl 0.1.0-beta.2 -> 0.1.0", unreleased)
        self.assertEqual(self.run_sync("--check"), 0)

    def test_version_mismatch_keeps_the_pin(self):
        sync_external.remote_manifest = lambda repo, ref: {"version": "9.9.9"}
        self.run_sync()
        self.assertEqual(self.entries()["gl"]["source"]["ref"], "v0.1.0-beta.2")


if __name__ == "__main__":
    unittest.main()
