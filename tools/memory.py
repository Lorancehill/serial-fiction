"""Local chapter archive and evidence-backed memory for one serial. Python 3.9+."""

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

import manuscript
import story_state
import style
from story_state import CLOSED, identity

KINDS = ("person", "relation", "knowledge", "disclosure", "world", "thread", "item", "timeline", "opening")
STATES = ("planted", "developed", "partial", "resolved", "retired")
SCHEMA = """
CREATE TABLE IF NOT EXISTS versions(
    n INTEGER, rev TEXT, body TEXT NOT NULL, PRIMARY KEY(n,rev));
CREATE TABLE IF NOT EXISTS notes(
    seq INTEGER PRIMARY KEY, n INTEGER, rev TEXT, payload TEXT, deps TEXT);
CREATE INDEX IF NOT EXISTS notes_by_chapter ON notes(n,seq);
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def packed(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def nonempty(value, size):
    return isinstance(value, str) and value.strip() and len(value) <= size


def read_sources(root, before=None, paths=None):
    chapters = root / "chapters"
    require(chapters.is_dir() and not chapters.is_symlink(), "Expected a local chapters/ folder")
    sources = {}
    for path in chapters.iterdir():
        if path.suffix.lower() not in (".md", ".txt"):
            continue
        m = re.fullmatch(r"([0-9]+)(?:[-_ ].*)?", path.stem)
        require(m and 0 < int(m[1]) < 10**9, "Use a positive chapter number: " + path.name)
        n = int(m[1])
        if before is not None and n >= before:
            continue
        require(path.is_file() and not path.is_symlink(), "Expected a local file: " + path.name)
        require(n not in sources, f"Duplicate chapter number {n}")
        body = path.read_text(encoding="utf-8-sig")
        require(body.strip(), f"Empty chapter {n}")
        rev = manuscript.text_revision(body)
        sources[n] = (rev, body)
        if paths is not None:
            paths[n] = path
    return dict(sorted(sources.items()))


def validate(data, rev, body, n):
    fields = {"rev", "summary", "events", "depends", "previous"}
    require(isinstance(data, dict) and not data.keys() - fields, "Invalid record fields")
    require(data.get("rev") == rev, "Source changed. Read this chapter again.")
    require(nonempty(data.get("summary"), 800), "Provide a short summary")
    events = data.get("events")
    require(isinstance(events, list), "events must be a list")
    seen = set()
    anchors = set()
    scenes = {}
    for i, event in enumerate(events):
        label = f"Event {i + 1}: "
        allowed = {"kind", "id", "text", "quote", "keys", "status", "due", "subject", "target"}
        allowed.update({"scene", "at", "stance", "source", "anchor", "supports", "causes",
                        "question", "answer", "setup", "reason", "reopen", "mention_only", "import_reason"})
        require(isinstance(event, dict) and not event.keys() - allowed, label + "invalid fields")
        kind, key = event.get("kind"), event.get("id")
        require(kind in KINDS and nonempty(key, 100), label + "invalid kind or id")
        require(isinstance(kind, str), label + "invalid kind")
        require(nonempty(event.get("text"), 500), label + "missing state text")
        quote = event.get("quote")
        require(nonempty(quote, 300) and quote in body, label + "quote absent from accepted text")
        require(body.count(quote) == 1, label + "quote ambiguous, supply more context")
        keys = event.get("keys", [])
        require(isinstance(keys, list) and all(nonempty(k, 100) for k in keys), label + "invalid keys")
        if kind in ("knowledge", "relation"):
            require(nonempty(event.get("subject"), 100), label + "missing subject")
        else:
            require("subject" not in event, label + "unexpected subject")
        if kind == "relation":
            require(nonempty(event.get("target"), 100), label + "missing relation target")
        else:
            require("target" not in event, label + "unexpected target")
        if kind == "thread":
            require(event.get("status") in STATES, label + "invalid thread status")
            if event.get("due") is not None:
                require(type(event["due"]) is int and event["due"] > 0, label + "invalid due")
        else:
            require(not {"status", "due", "mention_only"}.intersection(event), label + "thread-only field")
        story_state.validate_event(event, n, body)
        if "anchor" in event:
            require(event["anchor"] not in anchors, label + "duplicate anchor")
            anchors.add(event["anchor"])
        state_key = identity(event)
        if state_key in seen:
            require(kind in ("knowledge", "disclosure") and scenes[state_key] and
                    event.get("scene", 0) > scenes[state_key], label + "duplicate state or unordered scenes")
        seen.add(state_key)
        scenes[state_key] = event.get("scene")
    deps = data.get("depends", [])
    require(isinstance(deps, list) and all(type(x) is int for x in deps), "Invalid dependencies")
    return {"summary": data["summary"], "events": events, "depends": sorted(set(deps))}


def names_for(event):
    return [event["id"], *event.get("keys", []),
            *(event[f] for f in ("subject", "target") if event.get(f))]


def bind(payload, heads, valid):
    """Pin explicit sources and the previous mention of each changed state."""
    parents = set(payload["depends"])
    for event in payload["events"]:
        n = heads.get(identity(event) if payload.get("format") == 2 else (event["kind"], event["id"]))
        if n is not None:
            parents.add(n)
    return {str(n): valid.get(n) for n in sorted(parents)}


class Book:
    def __init__(self, db, sources, before=None):
        self.db, self.sources = db, sources
        self.before = before
        self.pending, self.valid, self.heads = {}, {}, {}
        self.notes, self.current, self.events = {}, {}, []
        self.keys = {}
        self.anchors, self.issues = {}, []
        self.incomplete = {}
        sql = """SELECT n,seq,rev,payload,deps FROM notes
                 WHERE seq IN (SELECT max(seq) FROM notes GROUP BY n)"""
        for n, seq, rev, data, deps in db.execute(sql):
            if before is None or n < before:
                self.notes[n] = (seq, rev, json.loads(data), json.loads(deps))
        archived = {r[0] for r in db.execute("SELECT DISTINCT n FROM versions")}
        self.missing = sorted(n for n in archived if n not in sources and (before is None or n < before))
        for n, (rev, body) in sources.items():
            if n not in self.notes:
                self.pending[n] = "unrecorded"
                continue
            seq, old_rev, payload, deps = self.notes[n]
            expected = bind(payload, self.heads, self.valid)
            if rev != old_rev:
                self.pending[n] = "revised"
            elif expected != deps or None in expected.values():
                self.pending[n] = "dependency changed"
            else:
                self.valid[n] = seq
            for event in payload["events"]:
                key = identity(event)
                self.heads[key] = n
                self.heads[key[:2]] = n
                if n in self.pending:
                    self.incomplete[key] = n
                    self.current.pop(key, None)
                    continue
                if not story_state.evaluate(event, n, payload.get("pins", {}), self.anchors, self.issues):
                    self.incomplete[key] = n
                    self.current.pop(key, None)
                    continue
                position = body.index(event["quote"])
                item = dict(event, chapter=n, line=body.count("\n", 0, position) + 1)
                if event["kind"] == "thread":
                    story_state.thread_view(item, self.current.get(key))
                self.events.append(item)
                self.current[key] = item
                self.keys.setdefault(key, set()).update(names_for(event))

    def coverage(self):
        numbers = list(self.sources)
        return {"accepted": len(numbers), "last": numbers[-1] if numbers else None,
                "recorded": len(self.valid), "pending": len(self.pending),
                "evidence_reviews": len(self.issues),
                "needs_review": list(self.pending.items())[:12],
                "removed": self.missing[:12], "removed_count": len(self.missing)}

    def record(self, n, data):
        require(n in self.sources, "Missing accepted chapter")
        rev, body = self.sources[n]
        payload = validate(data, rev, body, n)
        prev = self.notes.get(n)
        if n in self.valid and payload == prev[2]:
            return {"chapter": n, "seq": prev[0], "unchanged": True}
        require(all(0 < p < n for p in payload["depends"]), "Only earlier dependencies allowed")
        # The predecessor map must be evaluated before this chapter, never after it.
        prior = Book(self.db, {k: v for k, v in self.sources.items() if k < n}, before=n)
        for event in payload["events"]:
            if event["kind"] == "thread":
                story_state.validate_thread(event, prior.current.get(identity(event)))
        payload["format"] = 2
        payload["pins"] = story_state.pin_links(payload["events"], prior.anchors)
        if n in self.valid and payload == prev[2]:
            return {"chapter": n, "seq": prev[0], "unchanged": True}
        require(data.get("previous", 0) == (prev[0] if prev else 0),
                "Previous record changed. Read again and include previous.")
        deps = bind(payload, prior.heads, prior.valid)
        require(None not in deps.values(), "Record or review the earlier dependencies first")
        cur = self.db.execute("INSERT INTO notes(n,rev,payload,deps) VALUES(?,?,?,?)",
                              (n, rev, packed(payload), packed(deps)))
        return {"chapter": n, "seq": cur.lastrowid, "events": len(payload["events"])}

    def read(self, n):
        require(n in self.sources, "No such accepted chapter in scope")
        rev, body = self.sources[n]
        result = {"chapter": n, "rev": rev, "body": body}
        if n in self.notes:
            seq, _, payload, _ = self.notes[n]
            result["previous"] = seq
            if n in self.valid:
                result["record"] = {k: payload[k] for k in ("summary", "events", "depends")}
        if n in self.pending:
            result["review"] = self.pending[n]
        return result

    def matching(self, terms):
        # Expand only one hop. Do not recursively load a whole cast.
        hit = set()
        for key, names in self.keys.items():
            if any(t in name.casefold() for name in names for t in terms):
                hit.update(name.casefold() for name in names)
        return terms | hit

    def facts(self, terms, kind=None, history=False, key=None):
        aliases = self.matching(terms)
        rows = self.events if history else self.current.values()
        ranked = []
        for row in rows:
            if kind and row["kind"] != kind or key and row["id"] != key:
                continue
            names = names_for(row)
            haystack = "\n".join([*names, row["text"], row["quote"]]).casefold()
            direct = sum(t in haystack for t in terms)
            related = any(t in haystack for t in aliases)
            if terms and not direct and not related and not any(
                    term in name.casefold() for term in terms for name in self.keys[identity(row)]):
                continue
            ranked.append((direct, row["chapter"], row))
        ranked.sort(key=lambda x: x[:2], reverse=True)
        return [r[2] for r in ranked]

    def find(self, terms, join_wraps=False):
        results = []
        # Opt in for CJK phrases split by a single hard line break in scans
        # and plain-text editions. Do not join paragraphs or indented lines.
        # Match against the original string so offsets and quotes remain exact.
        patterns = {term: re.compile(r"\n?".join(re.escape(c) for c in term))
                    for term in terms if join_wraps and
                    re.fullmatch(r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]{2,100}", term)}
        for n, (_, body) in self.sources.items():
            lowered = body.lower()
            hits = []
            for term in terms:
                pos = lowered.find(term.lower())
                if pos >= 0:
                    hits.append((pos, False))
                elif term in patterns:
                    match = patterns[term].search(body)
                    if match:
                        hits.append((match.start(), True))
            if not hits:
                continue
            pos, wrapped = min(hits)
            row = {"chapter": n, "line": body.count("\n", 0, pos) + 1,
                   "excerpt": body[max(0, pos - 70):pos + 140], "score": len(hits)}
            if wrapped:
                row["via"] = "line-wrap"
            results.append(row)
        return sorted(results, key=lambda x: (x["score"], x["chapter"]), reverse=True)

    def context(self, terms, limit):
        result = self.coverage()
        flagged = {issue["chapter"] for issue in self.issues}
        recent = list(self.sources)[-3:]
        result["recent"] = [{"chapter": n, "summary": self.notes[n][2]["summary"]}
                            for n in recent if n in self.valid and n not in flagged]
        if recent:
            result["ending"] = self.sources[recent[-1]][1][-550:]
        auto = set()
        for item in self.current.values():
            if item["chapter"] in recent and item["kind"] in ("person", "relation", "thread", "item"):
                auto.update(s.casefold() for s in names_for(item))
        focus = terms or auto
        facts = self.facts(focus)
        result["relevant"] = facts[:limit]
        result["more_facts"] = max(0, len(facts) - limit)
        threads = [x for x in self.current.values()
                   if x["kind"] == "thread" and x["status"] not in CLOSED]
        threads.sort(key=lambda x: (x.get("due", 10**10), x["chapter"]))
        result["open_count"] = len(threads)
        result["watch"] = threads[:min(5, limit)]
        point = self.before or (result["last"] or 0) + 1
        due = [row["id"] for row in threads if row.get("due", point + 1) <= point]
        result["due_count"] = len(due)
        result["due_overflow"] = due[len(result["watch"]):][:limit]
        result["rules"] = self.facts(set(), "world")[:3]
        result["opening"] = self.facts(set(), "opening")[:2]
        passages = self.find(focus) if focus else []
        direct = {hit["chapter"] for hit in passages[:min(4, limit)]}
        linked = {}
        aliases = self.matching(focus)
        for row in result["relevant"]:
            n = row["chapter"]
            if not focus or n in direct or n in linked:
                continue
            key = identity(row)
            if not aliases.intersection(name.casefold() for name in self.keys[key]):
                continue
            body = self.sources[n][1]
            pos = body.index(row["quote"])
            linked[n] = dict(chapter=n, line=row["line"], via="evidence",
                             excerpt=body[max(0, pos - 70):pos + len(row["quote"]) + 70])
        result["passages"] = (passages[:1] + list(linked.values()) + passages[1:])[:min(4, limit)]
        return result


def page(items, args):
    return {"total": len(items), "offset": args.offset,
            "results": items[args.offset:args.offset + args.limit]}


def private_search(root, terms, args):
    folder = root / "private"
    require(not folder.is_symlink(), "Private directory must be local")
    hits = []
    for path in sorted(folder.glob("*.md")):
        require(path.is_file() and not path.is_symlink(), "Expected local notes")
        for line, text in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            if text.strip() and (not terms or any(t in text.casefold() for t in terms)):
                hits.append({"file": path.name, "line": line, "note": text[:500]})
    return {"private_only": True, **page(hits, args)}


def execute(root, args):
    require(1 <= args.limit <= 50 and args.offset >= 0, "Use limit 1..50 and offset >= 0")
    require(args.before is None or args.before > 0, "Expected a positive chapter cutoff")
    cmd = args.command
    terms = {t.casefold() for t in getattr(args, "terms", []) if t.strip()}
    if cmd == "plans":
        require(args.before is None, "Private notes have no historical cutoff")
        return private_search(root, terms, args)
    if cmd == "extract":
        require(args.before is None and 0 < args.chapter < 10**9,
                "extract sets its own chapter boundary; use a positive chapter number")
    preview = getattr(args, "check", False)
    require(cmd not in ("record", "batch", "accept", "prepare", "snapshots", "style-diff",
                        *style.WRITES) or args.before is None,
            "Cannot write in historical view")
    if cmd in ("record", "batch", "style-learn"):
        data = json.loads(Path(args.file).read_text(encoding="utf-8-sig")
                          if args.file else sys.stdin.buffer.read().decode("utf-8-sig"))
    state = root / ".serial-fiction"
    require((root / "chapters").is_dir(), "Run inside a book with a chapters/ directory")
    require(not state.is_symlink(), "Memory directory must be local")
    state.mkdir(mode=0o700, exist_ok=True)
    dbpath = state / "memory.sqlite3"
    require(not dbpath.is_symlink(), "Database must be local")
    db = sqlite3.connect(dbpath, timeout=15)
    try:
        db.executescript(SCHEMA + style.SCHEMA)
        db.execute("BEGIN IMMEDIATE")
        cutoff = args.before
        if cmd == "perspective" and args.scene and cutoff:
            cutoff += 1
        if cmd == "extract":
            cutoff = args.chapter + 1
        paths = {}
        sources = read_sources(root, cutoff, paths)
        known = set(db.execute("SELECT n,rev FROM versions"))
        db.executemany("INSERT INTO versions VALUES(?,?,?)",
                       ((n, rev, body) for n, (rev, body) in sources.items() if (n, rev) not in known))
        book = Book(db, sources, before=cutoff)
        if cmd == "status":
            result = book.coverage()
            result["queue"] = page(list(book.pending.items()), args)
            result["style_pending"] = page(style.queue(db, sources), args)
        elif cmd == "style-track":
            result = style.track(db, root, sources, args.chapter, args.draft)
        elif cmd == "style-diff":
            result = style.comparison(db, sources, args.chapter, args.draft_id)
        elif cmd == "style-learn":
            result = style.learn(db, sources, args.chapter, data)
        elif cmd == "style":
            result = page(style.profile(db, sources, args.scopes, args.review), args)
        elif cmd == "style-rule":
            result = style.decide(db, args)
        elif cmd in ("prepare", "accept"):
            result = manuscript.adopt(root, args, paths)
            if result.get("status") in ("created", "already accepted") and args.draft:
                destination = paths.get(args.chapter, root / "chapters" / f"{args.chapter:04d}.md")
                raw = destination.read_bytes()
                require(manuscript.digest(raw) == result["candidate"], "Chapter changed. Check status.")
                body = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
                rev = manuscript.text_revision(body)
                style.pair_accepted(db, args.chapter, rev, args.draft)
                accepted = {args.chapter: (rev, body)}
                if args.chapter in style.queue(db, accepted):
                    result["style_comparison"] = style.comparison(db, accepted, args.chapter)
        elif cmd == "snapshots":
            result = manuscript.snapshots(root, args.chapter, paths)
        elif cmd == "perspective":
            result = story_state.perspective(book, args)
        elif cmd == "impact":
            result = page(story_state.impact(book, args.anchor), args)
        elif cmd == "review":
            result = page(book.issues, args)
        elif cmd == "pending":
            result = book.coverage()
            result["chapters"] = [book.read(n) for n in list(book.pending)[args.offset:][:min(args.limit, 8)]]
        elif cmd == "extract":
            target = book.read(args.chapter)
            earlier = {n: source for n, source in sources.items() if n < args.chapter}
            prior = Book(db, earlier, before=args.chapter)
            result = {"chapter": target, "prior": prior.context(terms, args.limit),
                      "chapter_reviews": page([i for i in book.issues if i["chapter"] == args.chapter], args)}
        elif cmd == "read":
            result = book.read(args.chapter)
            if args.raw:
                result = {k: result[k] for k in ("chapter", "rev", "body")}
        elif cmd == "record":
            result = book.record(args.chapter, data)
            book = Book(db, sources)
            result["coverage"] = book.coverage()
        elif cmd == "batch":
            require(isinstance(data, list) and 1 <= len(data) <= 8, "Expected 1 to 8 records")
            written = []
            last = 0
            for entry in data:
                require(isinstance(entry, dict), "Each record must be an object")
                n = entry.pop("chapter", None)
                require(type(n) is int and n > last, "Use ascending chapter numbers")
                written.append(book.record(n, entry))
                last = n
                book = Book(db, sources)
            result = {"written": written, "coverage": book.coverage()}
        elif cmd == "find":
            require(terms, "Supply a literal search term")
            result = page(book.find(terms, join_wraps=args.join_wraps), args)
        elif cmd == "facts":
            rows = book.facts(terms, args.kind, args.history, args.id)
            for field in ("subject", "target"):
                value = getattr(args, field)
                if value:
                    rows = [row for row in rows if row.get(field) == value]
            if args.open:
                rows = [r for r in rows if r["kind"] == "thread" and r["status"] not in CLOSED]
            if args.due:
                point = args.before or (book.coverage()["last"] or 0) + 1
                rows = [r for r in rows if r["kind"] == "thread" and r["status"] not in CLOSED
                        and r.get("due", point + 1) <= point]
                rows.sort(key=lambda r: r["due"])
            result = {**book.coverage(), **page(rows, args)}
        elif cmd == "context":
            result = book.context(terms, args.limit)
            result["style"] = style.profile(db, sources, args.scope)[:min(5, args.limit)]
        elif cmd == "archive":
            require(args.before is None, "Archive is outside the historical view")
            rows = db.execute("SELECT rev FROM versions WHERE n=? ORDER BY rowid DESC", (args.chapter,))
            result = {"archive_only": True, "revisions": [row[0] for row in rows]}
            if args.rev:
                require(args.rev in result["revisions"], "No such revision")
                result["body"] = db.execute("SELECT body FROM versions WHERE n=? AND rev=?",
                                            (args.chapter, args.rev)).fetchone()[0]
                result["records"] = [dict(seq=s, data=json.loads(p)) for s, p in db.execute(
                    "SELECT seq,payload FROM notes WHERE n=? AND rev=? ORDER BY seq", (args.chapter, args.rev))]
        if preview:
            # Use exactly the live record/batch validators and dependency pins,
            # then discard the entire transaction. Candidate sequence numbers
            # are not durable and must not be returned as previous tokens.
            candidates = result["written"] if cmd == "batch" else [result]
            selected = {row["chapter"] for row in candidates}
            issues = [i for i in book.issues if i["chapter"] in selected]
            result = {"preview": True, "committed": False,
                      "candidates": [{k: v for k, v in row.items() if k not in ("seq", "coverage")}
                                     for row in candidates],
                      "coverage_if_committed": book.coverage(),
                      "candidate_pending": [[n, reason] for n, reason in book.pending.items() if n in selected],
                      "candidate_reviews": page(issues, args)}
            db.rollback()
        else:
            db.commit()
        return result
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--book", type=Path, default=Path.cwd(), help="Private book root")
    parser.add_argument("--before", type=int, help="Exclude this chapter and later chapters")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--offset", type=int, default=0)
    commands = parser.add_subparsers(dest="command", required=True)
    style.arguments(commands)
    commands.add_parser("status", help="Check accepted sources and extraction queue")
    commands.add_parser("review", help="Inspect broken evidence and causal links")
    commands.add_parser("impact", help="Preview loss of named evidence").add_argument("anchor", nargs="+")
    commands.add_parser("snapshots", help="List byte-exact chapter backups").add_argument("chapter", type=int)
    view = commands.add_parser("perspective", help="Rebuild knowledge before a scene")
    holder = view.add_mutually_exclusive_group(required=True)
    holder.add_argument("--subject")
    holder.add_argument("--reader", action="store_true")
    view.add_argument("--at", type=int)
    view.add_argument("--scene", type=int)
    view.add_argument("--id")
    for name in ("prepare", "accept"):
        sub = commands.add_parser(name)
        sub.add_argument("chapter", type=int)
        source = sub.add_mutually_exclusive_group(required=True)
        source.add_argument("--draft")
        source.add_argument("--restore")
        if name == "accept":
            sub.add_argument("--base", required=True)
            sub.add_argument("--candidate", required=True)
    commands.add_parser("pending", help="Read a batch of chapters awaiting extraction")
    extract = commands.add_parser("extract", help="Read one accepted chapter and relevant earlier context")
    extract.add_argument("chapter", type=int)
    extract.add_argument("terms", nargs="*", help="Names, objects and short phrases from the chapter")
    batch = commands.add_parser("batch", help="Record up to eight chapters atomically")
    batch.add_argument("--file", help="JSON array file, default stdin")
    batch.add_argument("--check", action="store_true", help="Validate the batch without committing records")
    for name in ("context", "facts", "find", "plans"):
        sub = commands.add_parser(name)
        sub.add_argument("terms", nargs="*", help="Separate names, objects and short phrases")
        if name == "context":
            sub.add_argument("--scope", action="append", default=[])
        if name == "find":
            sub.add_argument("--join-wraps", action="store_true",
                             help="Also find CJK words split by a single hard line break")
        if name == "facts":
            sub.add_argument("--kind", choices=KINDS)
            sub.add_argument("--id")
            sub.add_argument("--subject", help="Exact knowledge holder or relationship source")
            sub.add_argument("--target", help="Exact relationship target")
            sub.add_argument("--history", action="store_true")
            sub.add_argument("--open", action="store_true")
            sub.add_argument("--due", action="store_true")
    for name in ("read", "archive", "record"):
        sub = commands.add_parser(name)
        sub.add_argument("chapter", type=int)
        if name == "read":
            sub.add_argument("--raw", action="store_true", help="Show only current manuscript text")
        elif name == "archive":
            sub.add_argument("--rev", help="Inspect an old snapshot outside current canon")
        else:
            sub.add_argument("--file", help="Agent-generated JSON file, default stdin")
            sub.add_argument("--check", action="store_true", help="Validate the record without committing it")
    args = parser.parse_args()
    try:
        result = execute(args.book.resolve(), args)
        sys.stdout.buffer.write((packed(result) + "\n").encode("utf-8"))
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
