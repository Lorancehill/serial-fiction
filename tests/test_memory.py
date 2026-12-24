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

    def test_opt_in_chinese_line_wrap_lookup_keeps_exact_evidence(self):
        term = "\u91d1\u87ec\u812b\u6bbc"
        wrapped = term[:3] + "\n" + term[3:]
        self.write(1, "\u5979\u8aaa\u8981" + wrapped + "\u3002")
        self.write(2, term[:3] + "\n\n" + term[3:])
        self.write(3, term[:3] + "\n  " + term[3:])
        self.assertEqual(self.run_cli("find", term)["total"], 0)
        result = self.run_cli("find", term, "--join-wraps")
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["results"][0]["chapter"], 1)
        self.assertEqual(result["results"][0]["via"], "line-wrap")
        self.assertIn(wrapped, result["results"][0]["excerpt"])
        rev = self.run_cli("read", 1)["rev"]
        event = dict(kind="item", id="word", quote=term, text="Text")
        self.run_cli("record", 1, data=dict(rev=rev, summary="Test", events=[event]), fail=True)
        event["quote"] = wrapped
        self.record(1, [event])
        self.assertEqual(self.run_cli("facts", "--id", "word")["results"][0]["quote"], wrapped)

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


    def test_extraction_packet_respects_chapter_and_private_boundary(self):
        alias = "\u6cb3\u9e1f"
        prior_body = "Nell is " + alias + "."
        body = alias + " closes the door."
        self.write(1, prior_body)
        self.record(1, [dict(kind="person", id="Nell", text="Alias", keys=[alias],
                             quote=prior_body)])
        self.write(2, body)
        self.write(3, "FUTURE ACCEPTED SECRET")
        self.record(3, [], summary="FUTURE RECORD SECRET")
        (self.root / "private/notes.md").write_text("PRIVATE PLAN SECRET", encoding="utf-8")
        (self.root / "drafts/0002.md").write_text("REJECTED DRAFT SECRET", encoding="utf-8")
        packet = self.run_cli("extract", 2, alias)
        self.assertEqual(packet["chapter"]["body"], body)
        self.assertEqual(packet["chapter"]["rev"], self.run_cli("read", 2)["rev"])
        self.assertEqual(packet["prior"]["last"], 1)
        self.assertEqual(packet["prior"]["recorded"], 1)
        self.assertEqual(packet["prior"]["relevant"][0]["id"], "Nell")
        self.assertNotIn("SECRET", json.dumps(packet))
        self.run_cli("--before", 3, "extract", 2, fail=True)
        self.run_cli("extract", 0, fail=True)
        prior = self.record(2, [], summary="Old reading")["seq"]
        self.write(2, "The door was already open.")
        revised = self.run_cli("extract", 2, alias)["chapter"]
        self.assertEqual(revised["previous"], prior)
        self.assertEqual(revised["review"], "revised")
        self.assertNotIn("record", revised)
        self.assertNotIn("Old reading", str(revised))

    def test_record_check_is_not_a_commit_and_revalidates_source(self):
        self.write(1, "Nell found a key.")
        packet = self.run_cli("extract", 1)["chapter"]
        data = dict(rev=packet["rev"], summary="Key found",
                    events=[dict(kind="item", id="key", text="Nell has the key", quote="found a key")])
        check = self.run_cli("record", 1, "--check", data=data)
        self.assertTrue(check["preview"])
        self.assertFalse(check["committed"])
        self.assertEqual(check["coverage_if_committed"]["recorded"], 1)
        self.assertNotIn("seq", check["candidates"][0])
        self.assertEqual(self.run_cli("status")["recorded"], 0)
        self.assertEqual(self.run_cli("facts")["total"], 0)
        self.assertNotIn("previous", self.run_cli("read", 1))
        self.write(1, "Nell found a coat.")
        self.run_cli("record", 1, data=data, fail=True)
        self.run_cli("record", 1, "--check", data=data, fail=True)
        data["rev"] = self.run_cli("extract", 1)["chapter"]["rev"]
        data["events"][0].update(id="coat", quote="found a coat", text="Nell has the coat")
        self.run_cli("record", 1, "--check", data=data)
        self.run_cli("record", 1, data=data)
        self.assertEqual(self.run_cli("facts")["results"][0]["id"], "coat")
        self.assertTrue(self.run_cli("record", 1, "--check", data=data)["candidates"][0]["unchanged"])

    def test_batch_check_validates_dependencies_and_rolls_back(self):
        self.write(1, "Nell heard the report.")
        self.write(2, "Nell sold the coat.")
        pending = self.run_cli("pending")["chapters"]
        records = [
            dict(chapter=1, rev=pending[0]["rev"], summary="The report", events=[
                dict(kind="knowledge", id="brother", subject="Nell", scene=1, at=10,
                     stance="heard", source="porter", quote="heard the report",
                     text="The porter made a report", anchor="report")]),
            dict(chapter=2, rev=pending[1]["rev"], summary="A decision", events=[
                dict(kind="item", id="coat", quote="sold the coat", text="Coat sold",
                     causes=[["1:report"]], anchor="sale")])
        ]
        check = self.run_cli("batch", "--check", data=records)
        self.assertEqual(check["coverage_if_committed"]["recorded"], 2)
        self.assertEqual(check["candidate_reviews"]["total"], 0)
        self.assertFalse(check["candidate_pending"])
        self.assertEqual(self.run_cli("status")["recorded"], 0)
        self.assertEqual(self.run_cli("facts")["total"], 0)
        self.assertTrue(all("seq" not in row for row in check["candidates"]))
        records[1]["events"][0]["causes"] = [["1:missing"]]
        self.run_cli("batch", "--check", data=records, fail=True)
        self.assertEqual(self.run_cli("status")["recorded"], 0)
        records[1]["events"][0]["causes"] = [["1:report"]]
        commit = self.run_cli("batch", data=records)
        self.assertEqual(commit["coverage"]["recorded"], 2)
        self.assertEqual(self.run_cli("facts", "--id", "coat")["total"], 1)
        self.assertEqual(self.run_cli("review")["total"], 0)

    def test_question_lifecycle_due_and_aliases(self):
        self.write(1, "The coat hid a button.")
        event = dict(kind="thread", id="T6", status="planted", quote="a button", due=3,
                     text="Unidentified", keys=["brass"], question="What is inside?")
        others = [dict(event, id=f"T{i}") for i in range(1, 6)]
        self.record(1, [*others, event])
        self.write(2, "The lining rustled.")
        change = dict(kind="thread", id="T6", quote="rustled", text="Again", status="planted",
                      mention_only=True)
        self.record(2, [change])
        ctx = self.run_cli("--before", 3, "context", "brass")
        self.assertEqual((ctx["due_count"], ctx["due_overflow"]), (6, ["T6"]))
        self.assertEqual(self.run_cli("--limit", 2, "--offset", 4, "facts", "--due")["total"], 6)
        self.assertEqual(ctx["passages"][0]["via"], "evidence")
        view = self.run_cli("facts", "--id", "T6")["results"][0]
        self.assertEqual((view["due"], view["last_advanced"]), (3, 1))
        self.write(3, "Out fell the button.")
        rev = self.run_cli("read", 3)["rev"]
        close = dict(kind="thread", id="T6", status="resolved", quote="Out fell", text="Found")
        for bad in (dict(close, id="T06", answer="Button"), close):
            self.run_cli("record", 3, data=dict(rev=rev, events=[bad], summary="Test"), fail=True)
        self.record(3, [dict(close, answer="The hidden item was a button."),
                        dict(close, id="T1", status="developed", due=None)])
        self.assertEqual(self.run_cli("facts", "--due")["total"], 4)
        self.write(4, "It was a replica.")
        reopen = dict(close, status="developed", quote="replica")
        self.run_cli("record", 4, data=dict(rev=self.run_cli("read", 4)["rev"], events=[reopen],
                                            summary="Test"), fail=True)
        self.record(4, [dict(reopen, reopen=True, reason="Mistaken identification")])
        self.assertEqual(self.run_cli("facts", "--open")["total"], 6)

    def test_pawnshop_and_flashback(self):
        self.write(3, "She heard the news. She believed it.")
        event = dict(kind="knowledge", id="brother", subject="Xu", scene=1, at=10,
                     stance="heard", source="examiner", quote="heard", text="Death reported")
        self.record(3, [event, dict(event, scene=2, at=11, stance="believes", quote="believed",
                                    text="Believes him dead")])
        self.write(80, "He drank tea. Bo saw him.")
        self.record(80, [dict(kind="disclosure", id="brother", scene=1, quote="drank tea", text="Alive"),
                         dict(event, subject="Bo", source="sight", stance="observed",
                              at=25, text="Alive", quote="Bo saw")])
        self.write(130, "She met him.")
        self.record(130, [dict(event, at=70, quote="met him", stance="knows", text="Alive", source="sight")])

        def view(n, *args):
            return self.run_cli("--before", n, "perspective", *args)["results"]

        self.assertEqual(view(3, "--subject", "Xu", "--scene", 2, "--at", 15)[0]["stance"], "heard")
        self.assertFalse(view(80, "--reader"))
        self.assertEqual(view(90, "--reader")[0]["text"], "Alive")
        self.assertFalse(view(90, "--subject", "Shopkeeper", "--at", 40))
        self.assertEqual(view(131, "--subject", "Xu", "--at", 40)[0]["stance"], "believes")
        self.assertEqual(view(131, "--subject", "Xu", "--at", 71)[0]["text"], "Alive")
        self.assertEqual(self.run_cli("facts", "--kind", "knowledge")["total"], 2)
        self.write(140, "Before the report she expected him home.")
        self.record(140, [dict(event, quote="expected", at=8, text="Coming home")])
        self.assertFalse(view(131, "--subject", "Xu", "--at", 9))
        self.assertEqual(view(141, "--subject", "Xu", "--at", 71)[0]["text"], "Alive")
        self.write(142, "Another rumor.")
        self.record(142, [dict(kind="knowledge", subject="Xu", id="brother", text="Rumor",
                               quote="rumor")])
        result = self.run_cli("--before", 143, "perspective", "--subject", "Xu", "--at", 71)
        self.assertFalse(result["results"])
        self.assertTrue(result["review"])

    def test_independent_evidence_and_changed_motive(self):
        def fact(label, **fields):
            return dict(kind="timeline", id=label, text=label, quote=label, anchor=label, **fields)

        self.write(1, "mark training")
        self.record(1, [fact("mark"), fact("training")])
        self.write(2, "receipt")
        self.record(2, [fact("receipt")])
        self.write(3, "identity sale custody")
        proof = [["1:mark", "1:training"]]
        self.record(3, [fact("identity", supports=proof + [["2:receipt"]]),
                        fact("sale", causes=proof), fact("custody")])
        self.write(4, "deduction")
        self.record(4, [fact("deduction", supports=[["3:identity"]])])
        preview = self.run_cli("impact", "1:mark")["results"]
        self.assertEqual([r["alternative_survives"] for r in preview], [True, False])
        self.assertEqual(self.run_cli("impact", "1:mark", "2:receipt")["total"], 3)
        self.write(1, "mark training unrelated edit")
        self.record(1, [fact("mark"), fact("training")])
        self.assertEqual(self.run_cli("review")["total"], 0)
        self.write(1, "training")
        self.record(1, [fact("training")])
        self.assertEqual(self.run_cli("review")["total"], 2)
        self.assertEqual(self.run_cli("facts", "--id", "identity")["total"], 1)
        self.write(2, "No paper trail.")
        ids = {e["id"] for e in self.run_cli("facts")["results"]}
        self.assertEqual(ids, {"training", "sale", "custody"})
        self.assertEqual(self.run_cli("review")["total"], 3)
        self.write(5, "cycle")
        self.run_cli("record", 5, data=dict(rev=self.run_cli("read", 5)["rev"], summary="Test",
                                             events=[fact("cycle", supports=[["5:cycle"]])]), fail=True)

    def test_accept_and_restore_preserve_edits(self):
        draft = self.root / "drafts" / "adopt.md"
        draft.write_bytes(b"\xef\xbb\xbfOriginal.\r\n")
        args = (90, "--draft", draft.name)
        pre = self.run_cli("prepare", *args)
        accept = ("accept", *args, "--base", pre["base"], "--candidate", pre["candidate"])
        draft.write_bytes(b"Changed.")
        self.run_cli(*accept, fail=True)
        self.assertFalse(list(self.folder.iterdir()))
        draft.write_bytes(b"\xef\xbb\xbfOriginal.\r\n")
        self.assertEqual(self.run_cli(*accept)["status"], "created")
        self.assertEqual(self.run_cli(*accept)["status"], "already accepted")
        self.assertEqual(self.run_cli("status")["pending"], 1)
        self.record(90, [])
        path = self.folder / "0090.md"
        self.assertEqual(path.read_bytes(), draft.read_bytes())
        path.write_bytes(b"Author edit.")
        conflict = self.run_cli(*accept)
        self.assertEqual(conflict["status"], "conflict")
        self.assertEqual((self.root / conflict["proposal"]).read_bytes(), draft.read_bytes())
        snap = self.run_cli("snapshots", 90)
        self.assertIn(pre["candidate"], snap["snapshots"])
        self.assertEqual(self.run_cli("accept", 90, "--restore", pre["candidate"], "--base",
                                     snap["current"], "--candidate", pre["candidate"])["status"],
                         "merge required")
        self.assertEqual(path.read_bytes(), b"Author edit.")
        self.run_cli("prepare", 90, "--draft", "../0090.md", fail=True)
        self.run_cli("--before", 90, "snapshots", 90, fail=True)
        self.run_cli("prepare", 90, "--restore", "0" * 64, fail=True)

    def test_concurrent_accept(self):
        from concurrent.futures import ThreadPoolExecutor
        jobs = []
        for name in ("one.md", "two.md"):
            (self.root / "drafts" / name).write_text(name)
            pre = self.run_cli("prepare", 7, "--draft", name)
            jobs.append(("accept", 7, "--draft", name, "--candidate", pre["candidate"], "--base", "new"))
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda args: self.run_cli(*args), jobs))
        self.assertEqual(sorted(r["status"] for r in results), ["conflict", "created"])
        bodies = {(self.folder / "0007.md").read_text()}
        bodies.update((self.root / r["proposal"]).read_text() for r in results if "proposal" in r)
        self.assertEqual(bodies, {"one.md", "two.md"})

    def test_partial_import_and_local_payoff(self):
        self.write(91, "The old trail. A sound. A bell.")
        imported = dict(kind="thread", id="older", status="partial", quote="old trail",
                        text="Known route", import_reason="Only volume two is available")
        local = dict(kind="thread", id="sound", status="resolved", question="What rang?",
                     quote="A bell.", text="Identified", answer="A bell", setup="A sound.")
        self.record(91, [imported, local])
        self.assertEqual(self.run_cli("facts", "--open")["total"], 1)
        self.write(92, "A bell. A sound.")
        self.run_cli("record", 92, data=dict(rev=self.run_cli("read", 92)["rev"], summary="Order",
                                             events=[dict(local, id="other")]), fail=True)

    def test_ambiguous_knowledge_and_stale_source(self):
        self.write(1, "Rain.")
        self.record(1, [dict(kind="timeline", id="rain", text="Rain", quote="Rain", anchor="rain")])
        self.write(2, "A heard. A doubted.")
        event = dict(kind="knowledge", id="w", subject="A", scene=1, at=20, quote="heard",
                     text="Heard", supports=[["1:rain"]])
        self.record(2, [event, dict(event, scene=2, text="Doubt", quote="doubted")])
        args = ("--before", 3, "perspective", "--subject", "A", "--at", 25)
        self.assertEqual(self.run_cli(*args)["review"][0]["reason"], "ambiguous story order")
        self.write(1, "Sun.")
        self.assertEqual(self.run_cli(*args)["review"][0]["reason"], "review changed evidence")
        self.assertEqual(self.run_cli("context")["recent"], [])

    def test_legacy_record_dependencies(self):
        import sqlite3
        # Seed original note payloads with the old shared key chain.
        for n, person in enumerate(("A", "B"), start=1):
            self.write(n, person)
            ch = self.run_cli("read", n)
            record = dict(summary=person, depends=[], events=[
                dict(kind="knowledge", id="same", subject=person, quote=person, text=person)])
            with sqlite3.connect(self.root / ".serial-fiction/memory.sqlite3") as db:
                db.execute("INSERT INTO notes(n,rev,payload,deps) VALUES (?,?,?,?)",
                           (n, ch["rev"], json.dumps(record), "{}" if n == 1 else '{"1":1}'))
        self.assertEqual(self.run_cli("status")["recorded"], 2)
        self.assertEqual(self.run_cli("facts")["total"], 2)
        self.assertTrue(self.run_cli("record", 2, data=dict(record, rev=ch["rev"]))["unchanged"])
        self.write(1, "Edited")
        self.assertEqual(self.run_cli("status")["pending"], 2)


    def track_style(self, n, text, name="draft.md"):
        (self.root / "drafts" / name).write_text(text, encoding="utf-8")
        return self.run_cli("style-track", n, "--draft", name)

    def preference(self, pair, vote="support", scope="grief"):
        note = dict(scope=scope, id="gesture", change=1, vote=vote,
                    advice="End the beat on an unfinished task.")
        return dict(draft=pair["draft"], rev=pair["rev"], previous=pair["previous"],
                    origin="author", observations=[note])

    def learn_style(self, n, vote="support", scope="grief"):
        self.track_style(n, f"Scene {n}\nHe was devastated.")
        self.write(n, f"Scene {n}\nHe set out two cups.")
        pair = self.run_cli("style-diff", n)
        self.run_cli("style-learn", n, data=self.preference(pair, vote, scope))

    def test_style_in_place_edit_and_retry(self):
        original = "\u8bb8\u79be\u5f88\u96be\u8fc7\u3002"
        final = "\u5979\u6536\u8d77\u7b77\u5b50\u3002\n\u4e00\u53cc\u3002"
        saved = self.track_style(90, original)
        self.assertEqual(self.run_cli("status")["style_pending"]["total"], 0)
        (self.root / "drafts/draft.md").write_text(final, encoding="utf-8")
        args = (90, "--draft", "draft.md")
        pre = self.run_cli("prepare", *args)
        commit = ("accept", *args, "--base", pre["base"], "--candidate", pre["candidate"])
        pair = self.run_cli(*commit)["style_comparison"]
        self.assertEqual(pair["draft"], saved["draft"])
        self.assertEqual(pair["changes"][0]["before"], original)
        self.assertEqual(pair["changes"][0]["after"], final)
        self.assertEqual(pair["accepted_stats"]["sentences"], 2)
        self.assertEqual(self.run_cli("status")["style_pending"]["results"], [90])
        data = self.preference(pair)
        self.run_cli("style-learn", 90, data=data)
        self.assertTrue(self.run_cli("style-learn", 90, data=data)["unchanged"])
        self.assertNotIn("style_comparison", self.run_cli(*commit))
        self.assertEqual(self.run_cli("style", "grief")["total"], 0)
        self.assertEqual(self.run_cli("style", "--review")["results"][0]["status"], "candidate")
        self.assertEqual(self.run_cli("find", original)["total"], 0)
        self.assertNotIn(original, str(self.run_cli("context")))
        self.assertEqual(self.run_cli("facts")["total"], 0)

    def test_style_scope_cutoff_counter_and_author(self):
        self.learn_style(1)
        self.learn_style(2)
        self.assertEqual(self.run_cli("--before", 2, "style", "grief")["total"], 0)
        self.assertEqual(self.run_cli("context", "--scope", "battle")["style"], [])
        pref = self.run_cli("context", "--scope", "grief")["style"][0]
        self.assertEqual(pref["support"], [1, 2])
        self.learn_style(3, "counter")
        self.assertEqual(self.run_cli("style", "grief")["total"], 0)
        self.assertEqual(self.run_cli("style", "--review")["results"][0]["status"], "paused")
        self.learn_style(4)
        self.assertFalse(self.run_cli("style", "grief")["results"])
        self.learn_style(5)
        self.assertEqual(self.run_cli("style", "grief")["results"][0]["support"], [4, 5])
        rule = ("style-rule", "grief", "gesture")
        self.run_cli(*rule, "--block")
        self.assertEqual(self.run_cli("style", "grief")["total"], 0)
        self.run_cli(*rule, "--prefer", "Allow direct statements.")
        self.assertEqual(self.run_cli("style", "grief")["results"][0]["advice"],
                         "Allow direct statements.")
        self.run_cli(*rule, "--reset")
        self.assertEqual(self.run_cli("style", "grief")["results"][0]["status"], "active")
        self.run_cli("--before", 7, *rule, "--block", fail=True)

    def test_style_revision_invalidates_evidence(self):
        self.learn_style(1, scope="book")
        self.learn_style(2, scope="book")
        self.assertEqual(len(self.run_cli("context")["style"]), 1)
        pair = self.run_cli("style-diff", 2)
        self.write(2, "Changed again.")
        self.assertFalse(self.run_cli("context")["style"])
        self.assertEqual(self.run_cli("status")["style_pending"]["results"], [2])
        self.run_cli("style-learn", 2, data=self.preference(pair), fail=True)
        replacement = self.preference(self.run_cli("style-diff", 2), scope="book")
        self.run_cli("style-learn", 2, data=replacement)
        self.assertEqual(len(self.run_cli("context")["style"]), 1)
        (self.folder / "0001.md").unlink()
        self.assertFalse(self.run_cli("context")["style"])

    def test_style_ambiguous_sources_and_skip(self):
        self.track_style(3, "A")
        second = self.track_style(3, "B", "other.md")
        self.write(3, "C")
        self.assertEqual(len(self.run_cli("style-diff", 3)["choose"]), 2)
        pair = self.run_cli("style-diff", 3, "--draft-id", second["draft"])
        data = self.preference(pair)
        note = data["observations"][0]
        for bad in [dict(data, origin="model"), dict(data, origin="skip"),
                    dict(data, observations=[note, note]), dict(data, observations=[dict(note, change=2)])]:
            self.run_cli("style-learn", 3, data=bad, fail=True)
        self.run_cli("style-learn", 3, data=dict(data, origin="skip", observations=[]))
        self.run_cli("style-learn", 3, data=data, fail=True)
        self.assertEqual(self.run_cli("style", "--review")["total"], 0)
        self.assertEqual(self.run_cli("status")["style_pending"]["total"], 0)
        self.run_cli("style-track", 4, "--draft", "../chapters/0003.md", fail=True)
        self.run_cli("--before", 3, "style-diff", 3, fail=True)

    def test_style_same_file_and_identical_pairs(self):
        for n in (5, 6):
            self.track_style(n, "An explanation.")
            self.write(n, "A gesture.")
            self.run_cli("style-learn", n, data=self.preference(self.run_cli("style-diff", n)))
        self.assertEqual(self.run_cli("style", "grief")["total"], 0)
        self.track_style(7, "Same.")
        self.write(7, "Same.")
        self.assertEqual(self.run_cli("status")["style_pending"]["total"], 0)
        data = self.preference(self.run_cli("style-diff", 7))
        self.run_cli("style-learn", 7, data=data, fail=True)

    def test_style_adopted_variant_and_formatting(self):
        self.track_style(4, "Discarded alternative", "first.md")
        chosen = self.track_style(4, "A long pause. Then a knock.", "second.md")
        (self.root / "drafts/second.md").write_text("A long pause.\nThen a knock.")
        args = (4, "--draft", "second.md")
        pre = self.run_cli("prepare", *args)
        pair = self.run_cli("accept", *args, "--base", pre["base"],
                            "--candidate", pre["candidate"])["style_comparison"]
        self.assertEqual(pair["draft"], chosen["draft"])
        self.assertEqual(pair["changes"][0]["operation"], "reflow")
        self.assertEqual(self.run_cli("style-diff", 4), pair)
        self.track_style(5, "More   spaces.")
        self.write(5, "More spaces.")
        self.assertEqual(self.run_cli("style-diff", 5)["changes"], [])


if __name__ == "__main__":
    unittest.main()
