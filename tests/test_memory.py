"""Exercise the installed CLI in isolated synthetic book workspaces."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def execute(script, cwd, *args, data=None):
    raw = json.dumps(data, ensure_ascii=False).encode() if data is not None else b""
    return subprocess.run([sys.executable, str(script), *map(str, args)], cwd=cwd,
                          input=raw, capture_output=True, timeout=30)


class MemoryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "novel"
        created = execute(ROOT / "tools/new_book.py", ROOT, self.root)
        self.assertEqual(created.returncode, 0, created.stderr)
        self.tool = self.root / ".agents/skills/serial-fiction/tools/memory.py"
        self.folder = self.root / "chapters"

    def run_cli(self, *args, data=None, fail=False):
        res = execute(self.tool, self.root, *args, data=data)
        if fail:
            self.assertNotEqual(res.returncode, 0, res.stdout)
            return res.stderr
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    def write(self, n, body):
        (self.folder / f"{n:04d}.md").write_text(body, encoding="utf-8")

    def record(self, n, events, summary="A change", depends=None):
        ch = self.run_cli("read", n)
        data = dict(rev=ch["rev"], summary=summary, events=events, depends=depends or [],
                    previous=ch.get("previous", 0))
        return self.run_cli("record", n, data=data)

    def test_backlog_and_privacy(self):
        self.write(1, "Rain fell.")
        (self.root / "drafts/0002.md").write_text("Draft secret")
        (self.root / "private/notes.md").write_text("Secret plan")
        self.assertEqual(self.run_cli("status")["accepted"], 1)
        self.assertEqual(self.run_cli("plans", "secret")["total"], 1)
        self.assertEqual(self.run_cli("find", "secret")["total"], 0)
        self.assertEqual(self.run_cli("status")["pending"], 1)
        self.record(1, [], summary="Private interpretation")
        self.assertNotIn("record", self.run_cli("read", 1, "--raw"))
        self.assertNotIn("Secret plan", str(self.run_cli("context")))
        self.run_cli("--before", 2, "plans", fail=True)
        self.assertNotEqual(execute(ROOT / "tools/new_book.py", ROOT, self.root).returncode, 0)

    def test_revision_and_chain(self):
        self.write(1, "Old promise.")
        self.write(2, "She trusts him.")
        self.write(3, "The seal opens.")
        self.write(4, "Birds.")
        event = dict(kind="thread", id="T7", quote="Old promise.", status="planted", text="Oath")
        self.record(1, [event])
        self.record(2, [dict(kind="relation", id="A>B", subject="A", target="B",
                             quote="trusts", text="Trust")], depends=[1])
        self.record(3, [dict(event, quote="seal opens", status="resolved", text="Paid")])
        self.record(4, [], depends=[2])
        old = self.run_cli("read", 1)["rev"]
        self.write(1, "No oath.")
        self.assertEqual(self.run_cli("status")["pending"], 4)
        self.assertEqual(self.run_cli("facts")["total"], 0)
        self.assertEqual(self.run_cli("find", "promise")["total"], 0)
        self.assertEqual(self.run_cli("archive", 1, "--rev", old)["body"], "Old promise.")
        self.record(1, [])
        self.assertEqual(self.run_cli("status")["pending"], 3)
        self.record(2, [])
        self.record(3, [])
        self.record(4, [])
        self.assertEqual(self.run_cli("status")["pending"], 0)

    def test_evidence_is_atomic_and_idempotent(self):
        self.write(4, "No. No. The door opens.")
        event = dict(kind="item", id="lock", quote="door opens", text="Open")
        rev = self.run_cli("read", 4)["rev"]
        for bad in ["Invented evidence", "No."]:
            self.run_cli("record", 4, data=dict(rev=rev, summary="A", events=[
                event, dict(event, id="bad", quote=bad)]), fail=True)
        self.assertEqual(self.run_cli("facts")["total"], 0)
        self.record(4, [event])
        self.assertTrue(self.record(4, [event])["unchanged"])
        self.run_cli("record", 4, data=dict(rev=rev, summary="Lost update", events=[]), fail=True)
        self.write(4, "The door closes.")
        self.run_cli("record", 4, data=dict(rev=rev, summary="B", events=[]), fail=True)

    def test_historical_cutoff_and_aliases(self):
        self.write(1, "Nell is Nightbird.\nThe passage costs a coin.")
        self.write(2, "Kit trusts Nell. She hears the signal.")
        self.write(3, "The vault opens. Entry is now free.")
        rule = dict(kind="world", id="toll", quote="costs a coin", text="One coin")
        thread = dict(kind="thread", id="T1", status="planted", text="Call", quote="signal", due=3)
        self.record(1, [dict(kind="person", id="Nell", keys=["Nightbird"],
                             quote="Nell is Nightbird.", text="Alias"), rule])
        self.record(2, [dict(kind="relation", id="Kit>Nell", subject="Kit", target="Nell",
                             text="Trust", quote="Kit trusts Nell."),
                        dict(kind="knowledge", id="Nell:signal", subject="Nell",
                             text="Heard", quote="hears the signal", keys=["Kit"]),
                        thread])
        self.record(3, [dict(thread, status="resolved", text="Vault", quote="vault opens"),
                        dict(rule, quote="now free", text="Free")], summary="Future secret")
        before = self.run_cli("--before", 3, "context", "Nightbird")
        self.assertIn("Kit>Nell", str(before["relevant"]))
        self.assertIn("Nell:signal", str(before["relevant"]))
        self.assertEqual(self.run_cli("facts", "--kind", "knowledge", "--subject", "Kit")["total"], 0)
        self.assertEqual(self.run_cli("facts", "--kind", "knowledge", "--subject", "Nell")["total"], 1)
        self.assertEqual(self.run_cli("facts", "--subject", "Nell", "--target", "Kit")["total"], 0)
        self.assertEqual(self.run_cli("facts", "--subject", "Kit", "--target", "Nell")["total"], 1)
        self.assertEqual(before["open_count"], 1)
        self.assertEqual(before["rules"][0]["line"], 2)
        self.assertNotIn("vault", json.dumps(before).lower())
        self.assertNotIn("Future secret", str(before))
        self.assertEqual(self.run_cli("facts", "--open")["total"], 0)
        self.assertEqual(self.run_cli("facts", "--history", "--id", "T1")["total"], 2)
        self.assertEqual(self.run_cli("context")["rules"][0]["text"], "Free")
        self.run_cli("--before", 3, "read", 3, fail=True)

    def test_missing_and_duplicate_sources(self):
        self.write(1, "Before")
        self.record(1, [])
        self.write(2, "After")
        self.record(2, [], depends=[1])
        (self.folder / "1-other.txt").write_text("Other")
        self.run_cli("status", fail=True)
        (self.folder / "1-other.txt").unlink()
        (self.folder / "0001.md").unlink()
        status = self.run_cli("status")
        self.assertEqual(status["removed"], [1])
        self.assertEqual(status["pending"], 1)

    def test_chinese_substring_and_paging(self):
        term = "\u94dc\u94c3"
        for n in (3, 17, 863):
            self.write(n, "\u5979\u542c\u89c1" + term + "\u54cd\u4e86\u3002")
        page = self.run_cli("--before", 863, "--limit", 1, "--offset", 1, "find", term)
        self.assertEqual(page["total"], 2)
        self.assertEqual(page["results"][0]["chapter"], 3)
        self.assertIn(term, page["results"][0]["excerpt"])
        self.assertEqual(self.run_cli("status")["last"], 863)

    def test_batch_rollback_and_resume(self):
        for n in range(1, 5):
            self.write(n, f"Chapter {n}")
        pending = self.run_cli("--limit", 3, "pending")["chapters"]
        records = [dict(chapter=c["chapter"], rev=c["rev"], summary=c["body"], events=[])
                   for c in pending]
        records[-1]["depends"] = [4]
        self.run_cli("batch", data=records, fail=True)
        self.assertEqual(self.run_cli("status")["recorded"], 0)
        records[-1]["depends"] = [1, 2]
        self.assertEqual(self.run_cli("batch", data=records)["coverage"]["recorded"], 3)
        self.assertEqual(self.run_cli("pending")["chapters"][0]["chapter"], 4)


if __name__ == "__main__":
    unittest.main()
