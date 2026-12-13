#!/usr/bin/env python3
"""
Structural and functional tests for the Archwyn skill.

Run from the skill root:  python -m unittest discover -s tests -v
Requires python-pptx and PyYAML for the generator tests (skipped if missing).
"""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "archwyn"
SCRIPTS = SKILL_DIR / "scripts"
PY = sys.executable


def run(*args, cwd=ROOT):
    return subprocess.run([PY, *map(str, args)], cwd=cwd, capture_output=True, text=True)


def has(mod):
    return importlib.util.find_spec(mod) is not None


class TestSkillStructure(unittest.TestCase):
    def setUp(self):
        self.skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")

    def test_frontmatter(self):
        m = re.match(r"^---\n(.*?)\n---", self.skill, re.S)
        self.assertIsNotNone(m, "SKILL.md needs YAML frontmatter")
        if not has("yaml"):
            self.skipTest("PyYAML not installed")
        import yaml
        fm = yaml.safe_load(m.group(1))
        self.assertEqual(fm["name"], "archwyn")
        self.assertRegex(fm["name"], r"^[a-z0-9-]{1,64}$")
        self.assertLessEqual(len(fm["description"]), 1024)
        self.assertNotRegex(fm["description"], r"[<>]")
        self.assertTrue(set(fm) <= {"name", "description", "argument-hint", "license", "allowed-tools", "metadata", "compatibility"})
        self.assertLessEqual(len(fm.get("compatibility", "")), 500)

    def test_skill_md_is_concise(self):
        self.assertLess(len(self.skill.splitlines()), 500, "keep SKILL.md under 500 lines")

    def test_single_skill_md(self):
        found = [p for p in ROOT.rglob("SKILL.md") if "evals" not in p.relative_to(ROOT).parts[:1]]
        self.assertEqual(found, [SKILL_DIR / "SKILL.md"])

    def test_referenced_files_exist(self):
        for ref in set(re.findall(r"`((?:references|templates|scripts)/[\w./-]+)`", self.skill)):
            self.assertTrue((SKILL_DIR / ref).exists(), f"SKILL.md references missing file {ref}")
        runtime_files = {"project-context.md"}  # written by the skill in the user's project, not shipped
        for name in set(re.findall(r"`([a-z-]+\.md)`", self.skill)) - runtime_files:
            if (SKILL_DIR / "templates" / name).exists() or (SKILL_DIR / "references" / name).exists():
                continue
            self.fail(f"SKILL.md routes to {name}, which is in neither references/ nor templates/")

    def test_every_reference_is_routed(self):
        for f in (SKILL_DIR / "references").glob("*.md"):
            self.assertIn(f.stem, self.skill, f"references/{f.name} is never mentioned in SKILL.md")

    def test_every_template_is_listed(self):
        for f in (SKILL_DIR / "templates").glob("*.md"):
            self.assertIn(f.stem, self.skill, f"templates/{f.name} is never mentioned in SKILL.md")

    def test_long_references_have_contents(self):
        for f in (SKILL_DIR / "references").glob("*.md"):
            text = f.read_text(encoding="utf-8")
            if len(text.splitlines()) > 300:
                self.assertIn("## Contents", text, f"{f.name} is long and needs a table of contents")

    def test_examples_present(self):
        for ex in ("aws-landing-zone", "azure-landing-zone", "gcp-landing-zone", "hybrid-cloud",
                   "kubernetes-platform", "enterprise-devsecops"):
            self.assertTrue((ROOT / "examples" / ex / "README.md").exists(), ex)

    def test_no_hardcoded_prices_in_guidance(self):
        pattern = re.compile(r"(?:USD|\$|€|£)\s?\d+(?:[.,]\d+)?\s*(?:/|per)\s*(?:hour|hr|month|GB|vCPU)", re.I)
        for f in list((SKILL_DIR / "references").glob("*.md")) + list((ROOT / "examples").rglob("*.md")):
            hits = pattern.findall(f.read_text(encoding="utf-8"))
            self.assertEqual(hits, [], f"{f} appears to contain a hard-coded price: {hits}")


ROUTING_CASES = {
    "Design AWS landing zone": ["aws-architecture", "enterprise-architecture"],
    "Build Azure infrastructure": ["azure-architecture", "networking"],
    "Compare AWS and GCP": ["multi-cloud-decision"],
    "Design Kubernetes platform": ["platform-engineering", "kubernetes"],
    "Create GitLab CI pipeline": ["devsecops"],
    "Design hybrid connectivity": ["networking", "hybrid-cloud"],
    "Create architecture PPT": ["solution-architecture", "powerpoint-design"],
    "Perform security assessment": ["cloud-security"],
    "Optimize AWS costs": ["finops"],
    "Migrate VMware workloads": ["migration-modernization", "hybrid-cloud"],
    "Design observability": ["sre-observability"],
    "Build AI platform": ["data-ai-architecture"],
}


class TestRouting(unittest.TestCase):
    """Every specialist named in the routing examples must exist and be named in the routing table."""

    def test_routing_targets_exist_and_are_routed(self):
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        table = skill.split("## 3. Specialist routing", 1)[1].split("## 4.", 1)[0]
        for request, modules in ROUTING_CASES.items():
            for mod in modules:
                self.assertTrue((SKILL_DIR / "references" / f"{mod}.md").exists(), f"{request}: {mod} missing")
                self.assertIn(f"{mod}.md", table, f"{request}: {mod}.md not in routing table")


@unittest.skipUnless(has("pptx"), "python-pptx not installed")
class TestPptx(unittest.TestCase):
    def test_example_deck_builds_and_is_editable(self):
        with tempfile.TemporaryDirectory() as d:
            spec = Path(d) / "deck.json"
            out = Path(d) / "deck.pptx"
            spec.write_text(run(SCRIPTS / "generate_pptx.py", "--example").stdout)
            r = run(SCRIPTS / "generate_pptx.py", spec, "-o", out)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            from pptx import Presentation
            prs = Presentation(str(out))
            self.assertGreaterEqual(len(prs.slides), 8)
            text_shapes = sum(1 for s in prs.slides for sh in s.shapes if sh.has_text_frame)
            self.assertGreater(text_shapes, 50, "deck should be native, editable text")
            connectors = sum(1 for s in prs.slides for sh in s.shapes if sh.shape_type == 9 or "Connector" in sh.name)
            self.assertGreater(connectors, 0, "architecture slide should use native connectors")

    def test_every_slide_type_renders(self):
        sys.path.insert(0, str(SCRIPTS))
        import generate_pptx as g
        spec = {"slides": [{"type": t, "title": t} for t in g.Deck.TYPES]}
        prs = g.Deck(spec).build()
        self.assertEqual(len(prs.slides), len(g.Deck.TYPES))
        self.assertEqual(g.check(prs), [])

    def test_unknown_type_fails(self):
        sys.path.insert(0, str(SCRIPTS))
        import generate_pptx as g
        with self.assertRaises(ValueError):
            g.Deck({"slides": [{"type": "nope"}]}).build()


class TestDiagrams(unittest.TestCase):
    @unittest.skipUnless(has("yaml"), "PyYAML not installed")
    def test_example_model_generates_valid_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            model = Path(d) / "model.yaml"
            model.write_text(run(SCRIPTS / "generate_architecture_diagrams.py", "--example").stdout)
            r = run(SCRIPTS / "generate_architecture_diagrams.py", model, "--out", d)
            self.assertEqual(r.returncode, 0, r.stderr)
            for ext in (".mmd", ".puml", ".dsl", ".drawio"):
                self.assertTrue((Path(d) / f"model{ext}").exists(), ext)
            v = run(SCRIPTS / "validate_diagrams.py", d, "--strict", "--no-render")
            self.assertEqual(v.returncode, 0, v.stdout)

    def test_dangling_reference_rejected(self):
        r = run(SCRIPTS / "generate_architecture_diagrams.py", ROOT / "tests/fixtures/bad/dangling-model.json",
                "--out", tempfile.mkdtemp())
        self.assertEqual(r.returncode, 2)

    def test_validator_flags_broken_mermaid(self):
        r = run(SCRIPTS / "validate_diagrams.py", ROOT / "tests/fixtures/bad/unclosed.mmd", "--no-render")
        self.assertEqual(r.returncode, 1)
        self.assertIn("not closed", r.stdout)

    def test_docs_and_examples_diagrams_valid(self):
        r = run(SCRIPTS / "validate_diagrams.py", SKILL_DIR / "references", ROOT / "examples", SKILL_DIR / "templates", "--no-render")
        self.assertEqual(r.returncode, 0, r.stdout)


class TestArtifacts(unittest.TestCase):
    def test_examples_have_no_errors(self):
        r = run(SCRIPTS / "validate_artifacts.py", ROOT / "examples", "--format", "json")
        findings = json.loads(r.stdout)
        errors = [f for f in findings if f["severity"] == "ERROR"]
        self.assertEqual(errors, [], errors)

    def test_bad_fixtures_are_caught(self):
        r = run(SCRIPTS / "validate_artifacts.py", ROOT / "tests/fixtures/bad", "--format", "json")
        rules = {f["rule"] for f in json.loads(r.stdout) if f["severity"] == "ERROR"}
        for expected in ("tf-open-admin", "tf-public-db", "tf-encryption", "tf-module-pin", "secret",
                         "k8s-privileged", "k8s-image-tag", "k8s-secret-env", "docker-pin", "docker-secret"):
            self.assertIn(expected, rules)
        self.assertEqual(r.returncode, 1)


class TestEvals(unittest.TestCase):
    def test_eval_cases_well_formed(self):
        # evals/results/ holds `claude plugin eval` run reports, not cases
        cases = [p for p in (ROOT / "evals").iterdir() if p.is_dir() and p.name != "results"]
        self.assertGreaterEqual(len(cases), 10)
        for c in cases:
            self.assertRegex(c.name, r"^[a-z][a-z0-9-]*$")
            prompt = (c / "prompt.md").read_text()
            self.assertTrue(prompt.startswith("---\n"))
            case = (c / "case.yaml").read_text()
            self.assertIn('schema_version: "1.1"', case)
            self.assertIn(f"name: {c.name}", case)
            graders = list((c / "graders").glob("*.md"))
            self.assertGreater(len(graders), 0)
            for g in graders:
                self.assertRegex(g.read_text(), r"^---\ntype: (llm|tool_used)\n")



class PluginPackagingTests(unittest.TestCase):
    """The plugin installs from the clan marketplace at the repo root."""

    def setUp(self):
        self.plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT.parent.parent / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.entry = next((p for p in market["plugins"] if p["name"] == "archwyn"), None)
        self.assertIsNotNone(self.entry, "archwyn missing from the clan marketplace.json")
        self.skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")

    def test_versions_match(self):
        meta = re.search(r'^\s+version:\s*"([^"]+)"', self.skill, re.M)
        self.assertIsNotNone(meta, "SKILL.md metadata needs a version")
        versions = {
            "plugin.json": self.plugin["version"],
            "marketplace.json": self.entry["version"],
            "SKILL.md": meta.group(1),
        }
        self.assertEqual(len(set(versions.values())), 1, versions)

    def test_marketplace_points_at_plugin_folder(self):
        # Unreleased: the local folder. Released: the folder in the clan repo at its release tag
        # (scripts/release.py bump sets this).
        pinned = {
            "source": "git-subdir",
            "url": "https://github.com/nubeninja/clan.git",
            "path": "plugins/archwyn",
            "ref": f"archwyn-v{self.plugin['version']}",
        }
        self.assertIn(self.entry["source"], ("./plugins/archwyn", pinned))
        self.assertEqual(self.plugin["name"], "archwyn")

    def test_skill_folder_matches_name(self):
        self.assertTrue((ROOT / "skills" / self.plugin["name"] / "SKILL.md").exists())

    def test_commands_have_descriptions(self):
        cmds = sorted((ROOT / "commands").glob("*.md"))
        self.assertGreaterEqual(len(cmds), 1)
        for c in cmds:
            self.assertRegex(c.read_text(encoding="utf-8"), r"^---\ndescription: .+\n", c.name)

    def test_diagrams_use_archsmith(self):
        self.assertIn("archsmith", self.skill)
        refs = (SKILL_DIR / "references" / "architecture-diagrams.md").read_text(encoding="utf-8")
        self.assertIn("archsmith", refs)

if __name__ == "__main__":
    unittest.main()
