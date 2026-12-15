import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_eval_site as b  # noqa: E402

LOG = """\x1b[2mnoise\x1b[0m
    ✗ 01-some-grader (weight 1): judge votes: FAIL FAIL FAIL
✓ good-case  with 1.00  without 0.50  Δ +0.50  (2 runs)  $0.30
✗ bad-case  with 0.75  without 0.75  Δ 0.00  (2 runs)  $0.20
CASE  WITH  W/OUT Δ  RUNS COST  NOTES
2 case(s) · mean Δ +0.25 · 120s · $0.50
"""


class BuildEvalSite(unittest.TestCase):
    def test_parse_log(self):
        p = b.parse_log(LOG)
        self.assertEqual([c["name"] for c in p["cases"]], ["good-case", "bad-case"])
        self.assertTrue(p["cases"][0]["ok"])
        self.assertFalse(p["cases"][1]["ok"])
        self.assertEqual(p["total"], {"cases": 2, "delta": "+0.25"})

    def test_build_site(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            d = t / "in" / "eval-demo"
            d.mkdir(parents=True)
            (d / "eval.log").write_text(LOG)
            (d / "report.html").write_text("<html></html>")
            rows = b.build(t / "in", t / "out", {"sha": "abcdef123", "ref": "main"})
            self.assertEqual(rows[0]["passed"], 1)
            index = (t / "out" / "index.html").read_text()
            self.assertIn("demo/report.html", index)
            self.assertIn("FAIL", index)
            self.assertTrue((t / "out" / "demo" / "report.html").exists())

    def test_single_artifact_layout(self):
        # download-artifact extracts a lone matching artifact straight into the folder
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "in").mkdir()
            (t / "in" / "eval.log").write_text(LOG)
            (t / "in" / "run-info.json").write_text('{"plugin": "solo"}')
            rows = b.build(t / "in", t / "out", {})
            self.assertEqual([r["plugin"] for r in rows], ["solo"])
            self.assertTrue((t / "out" / "solo" / "eval.log").exists())


if __name__ == "__main__":
    unittest.main()
