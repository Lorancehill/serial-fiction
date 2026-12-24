"""Check the actual upload artifact, not only the local skill source."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_gemini_web


class GeminiWebBuild(unittest.TestCase):
    def test_upload_artifact(self):
        with tempfile.TemporaryDirectory() as parent:
            out = Path(parent) / "upload"
            subprocess.run([sys.executable, str(ROOT / "tools/build_gemini_web.py"), str(out)], check=True)
            self.assertEqual([p.name for p in out.iterdir()], ["SKILL.md"])
            body = (out / "SKILL.md").read_text(encoding="utf-8")
            self.assertEqual(body, build_gemini_web.render())
            self.assertTrue(body.startswith("---\nname: serial-fiction-web\n"))
            self.assertNotRegex(body, r"(?i)(tools/[^\s]+\.py|python[23]?\s+|\.agents/skills/|```(?:bash|python|shell)|M style-(?:learn|track)|local mode)")
            self.assertIn("no filesystem, database or executable helper", body)
            self.assertIn("When extracting a selected accepted chapter", body)
            self.assertIn("viewpoint character's immediate want and the choice on which something turns", body)
            self.assertIn("Skip unclear authorship", body)
            for name in ("names", "continuity", "narration", "scenes", "scene-research"):
                shared = (ROOT / "references" / (name + ".md")).read_text(encoding="utf-8").strip()
                if name != "continuity":
                    self.assertEqual(body.count(shared), 1)
            self.assertIn("# Continuity and payoff", body)
            self.assertNotIn("references/", body)
            self.assertIn("manual context transfer", body)

    def test_reject_stale_or_ambiguous_source(self):
        for source in ("unrelated", "anchor anchor"):
            with self.assertRaises(ValueError):
                build_gemini_web.replace_once(source, "anchor", "replacement")

    def test_distinct_reversible_trial_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as parent:
            out = Path(parent) / "test"
            build_gemini_web.build(out, "serial-fiction-web-trial")
            data = (out / "SKILL.md").read_bytes()
            self.assertEqual(data.decode("utf-8"), build_gemini_web.render().replace(
                "name: serial-fiction-web\n", "name: serial-fiction-web-trial\n", 1))
            with self.assertRaises(FileExistsError):
                build_gemini_web.build(out)
            self.assertEqual((out / "SKILL.md").read_bytes(), data)
            with self.assertRaises(ValueError):
                build_gemini_web.render("../unsafe")


if __name__ == "__main__":
    unittest.main()
