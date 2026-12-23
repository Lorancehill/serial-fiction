"""Private, revision-bound writing preferences. The agent interprets change intent."""

import difflib
import json
import re
from statistics import median

from manuscript import text_revision


SCHEMA = """
CREATE TABLE IF NOT EXISTS style_drafts(
    n INTEGER, draft TEXT, name TEXT, base TEXT, body TEXT,
    PRIMARY KEY(n,draft));
CREATE TABLE IF NOT EXISTS style_pairs(
    n INTEGER, rev TEXT, draft TEXT, PRIMARY KEY(n,rev));
CREATE TABLE IF NOT EXISTS style_notes(
    n INTEGER PRIMARY KEY, rev TEXT, draft TEXT, notes TEXT, generation INTEGER);
CREATE TABLE IF NOT EXISTS style_rules(
    scope TEXT, id TEXT, advice TEXT, PRIMARY KEY(scope,id));
"""

WRITES = ("style-track", "style-learn", "style-rule")


def arguments(commands):
    track = commands.add_parser("style-track", help="Save the model draft before handing it to the author")
    track.add_argument("chapter", type=int)
    track.add_argument("--draft", required=True)
    diff = commands.add_parser("style-diff", help="Compare a tracked draft with accepted prose")
    diff.add_argument("chapter", type=int)
    diff.add_argument("--draft-id")
    learn = commands.add_parser("style-learn", help="Replace this chapter's verified style observations")
    learn.add_argument("chapter", type=int)
    learn.add_argument("--file")
    profile = commands.add_parser("style", help="Recall book and matching scene preferences")
    profile.add_argument("scopes", nargs="*")
    profile.add_argument("--review", action="store_true")
    rule = commands.add_parser("style-rule", help="Apply an explicit author decision")
    rule.add_argument("scope")
    rule.add_argument("id")
    action = rule.add_mutually_exclusive_group(required=True)
    action.add_argument("--prefer")
    action.add_argument("--block", action="store_true")
    action.add_argument("--reset", action="store_true")


def track(db, root, sources, n, name):
    folder = root / "drafts"
    path = folder / name
    if (not 0 < n < 10**9 or folder.is_symlink() or path.name != name
            or path.suffix.lower() not in (".md", ".txt") or path.is_symlink() or not path.is_file()):
        raise ValueError("Use a positive chapter and a local file inside drafts/")
    body = path.read_text(encoding="utf-8-sig")
    if not body.strip():
        raise ValueError("Expected a nonempty model draft")
    draft = text_revision(body)
    base = sources[n][0] if n in sources else None
    db.execute("INSERT OR IGNORE INTO style_drafts VALUES(?,?,?,?,?)", (n, draft, name, base, body))
    return dict(chapter=n, draft=draft, base=base)


def pair_accepted(db, n, rev, name):
    """An adopted filename can distinguish alternatives, never revisions of the same file."""
    if not name:
        return
    ids = db.execute("SELECT draft FROM style_drafts WHERE n=? AND name=? AND base IS NOT ?",
                     (n, name, rev)).fetchall()
    if len(ids) == 1:
        db.execute("INSERT OR IGNORE INTO style_pairs VALUES(?,?,?)", (n, rev, ids[0][0]))


def queue(db, sources):
    pending = set()
    excluded = set()
    rows = db.execute("""SELECT d.n, d.draft, d.base, s.rev
                         FROM style_drafts d LEFT JOIN style_notes s ON d.n=s.n""")
    for n, draft, base, reviewed in rows:
        if n in sources:
            rev = sources[n][0]
            if rev in (draft, reviewed):
                excluded.add(n)
            elif base != rev:
                pending.add(n)
    return sorted(pending - excluded)


def changes(draft, final):
    """Keep aligned paragraphs, including sentence splits and joins within a paragraph."""
    old, new = draft.splitlines(), final.splitlines()
    matcher = difflib.SequenceMatcher(None, old, new, autojunk=False)
    result = []
    for tag, a, b, c, d in matcher.get_opcodes():
        if tag == "equal":
            continue
        before, after = "\n".join(old[a:b]), "\n".join(new[c:d])
        if before.strip() == after.strip():
            continue
        if "".join(before.split()) == "".join(after.split()):
            if len(old[a:b]) == len(new[c:d]):
                continue
            tag = "reflow"
        result.append(dict(change=len(result) + 1, operation=tag, old_line=a + 1, new_line=c + 1,
                           before=before, after=after, preceding=new[c - 1][-120:] if c else "",
                           following=new[d][:120] if d < len(new) else ""))
    return result


def indicators(text):
    paragraphs = [line for line in text.splitlines() if line.strip()]
    sentences = re.split(r"[.!?\u3002\uff01\uff1f\u2026]+", text)
    lengths = [sum(ch.isalnum() for ch in sentence) for sentence in sentences]
    lengths = [count for count in lengths if count]
    return dict(paragraphs=len(paragraphs), sentences=len(lengths),
                median_length=median(lengths) if lengths else 0)


def comparison(db, sources, n, draft_id=None):
    if n not in sources:
        raise ValueError("Expected an accepted chapter")
    rev, final = sources[n]
    drafts = db.execute("SELECT draft,name,body,base FROM style_drafts WHERE n=? ORDER BY rowid",
                        (n,)).fetchall()
    if not drafts:
        raise ValueError("Missing original model draft")
    current = db.execute("SELECT generation,draft,rev,notes FROM style_notes WHERE n=?", (n,)).fetchone()
    pair = db.execute("SELECT draft FROM style_pairs WHERE n=? AND rev=?", (n, rev)).fetchone()
    if draft_id is None:
        if pair:
            draft_id = pair[0]
        elif len(drafts) == 1:
            draft_id = drafts[0][0]
        else:
            return dict(chapter=n, rev=rev, choose=[dict(draft=k, name=name) for k, name, _, _ in drafts])
    for key, name, body, base in drafts:
        if key == draft_id:
            if base == rev:
                raise ValueError("The accepted chapter still matches the pre-draft version")
            matched = current and current[1:3] == (key, rev)
            return dict(chapter=n, draft=key, rev=rev, previous=current[0] if current else 0,
                        reviewed=bool(matched), observations=json.loads(current[3]) if matched else [],
                        original_stats=indicators(body), accepted_stats=indicators(final),
                        changes=changes(body, final))
    raise ValueError("Unknown draft for this chapter")


def label(value):
    if not isinstance(value, str) or not re.fullmatch(r"[^\s]{1,80}", value):
        raise ValueError("Give the preference a short ID and scope without spaces")
    return value


def guidance(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 240:
        raise ValueError("Use one short, reusable style observation")
    return value.strip()


def learn(db, sources, n, data):
    fields = {"draft", "rev", "previous", "origin", "observations"}
    if not isinstance(data, dict) or set(data) != fields or not isinstance(data["draft"], str):
        raise ValueError("Supply draft, rev, previous, origin and observations from a fresh comparison")
    pair = comparison(db, sources, n, data["draft"])
    if pair["rev"] != data["rev"]:
        raise ValueError("Accepted text changed. Compare again.")
    notes = data["observations"]
    if not isinstance(notes, list) or len(notes) > 12:
        raise ValueError("Expected up to twelve observations per chapter")
    if data["origin"] not in ("author", "skip") or (notes and data["origin"] != "author"):
        raise ValueError("Only attributable author edits supply preferences")
    seen = set()
    for note in notes:
        if not isinstance(note, dict) or set(note) != {"scope", "id", "advice", "change", "vote"}:
            raise ValueError("Each observation needs scope, id, advice, change and vote")
        key = label(note["scope"]), label(note["id"])
        if key in seen:
            raise ValueError("Combine repeated edits under one scoped preference per chapter")
        seen.add(key)
        guidance(note["advice"])
        index = note["change"]
        if type(index) is not int or not 1 <= index <= len(pair["changes"]):
            raise ValueError("Cite a real change from this comparison")
        if note["vote"] not in ("support", "counter"):
            raise ValueError("Expected support or counter")
    if pair["reviewed"] and pair["observations"] == notes:
        return dict(chapter=n, unchanged=True)
    if type(data["previous"]) is not int or data["previous"] != pair["previous"]:
        raise ValueError("The review changed. Compare again.")
    db.execute("INSERT OR REPLACE INTO style_pairs VALUES(?,?,?)", (n, pair["rev"], pair["draft"]))
    db.execute("INSERT OR REPLACE INTO style_notes VALUES(?,?,?,?,?)",
               (n, pair["rev"], pair["draft"], json.dumps(notes, ensure_ascii=False), pair["previous"] + 1))
    return dict(chapter=n, observations=len(notes))


def profile(db, sources, scopes, review=False):
    """Rebuild from current chapter revisions only. A contrary edit pauses a habit."""
    groups = {}
    allowed = {"book", *scopes}
    for n, rev, draft, notes in db.execute("SELECT n,rev,draft,notes FROM style_notes ORDER BY n"):
        if n not in sources or sources[n][0] != rev:
            continue
        for note in json.loads(notes):
            key = note["scope"], note["id"]
            if not review and key[0] not in allowed:
                continue
            group = groups.setdefault(key, dict(support=[], counters=[], samples=set()))
            if (draft, rev) in group["samples"]:
                continue
            group["samples"].add((draft, rev))
            group["advice"] = note["advice"]
            if note["vote"] == "counter":
                group["counters"].append(n)
                group["support"].clear()
            else:
                group["support"].append(n)

    for scope, key, advice in db.execute("SELECT scope,id,advice FROM style_rules"):
        if review or scope in allowed:
            group = groups.setdefault((scope, key), dict(support=[], counters=[]))
            group["override"] = advice

    result = []
    for (scope, key), group in groups.items():
        support = group["support"]
        if "override" in group:
            status = "explicit" if group["override"] else "blocked"
        elif len(support) >= 2:
            status = "active"
        else:
            status = "paused" if group["counters"] else "candidate"
        if not review and status not in ("active", "explicit"):
            continue
        result.append(dict(scope=scope, id=key, advice=group.get("override", group.get("advice")),
                           status=status, support=support, counters=group["counters"]))
    result.sort(key=lambda r: (r["status"] != "explicit", r["scope"] == "book",
                               -len(r["support"]), r["scope"], r["id"]))
    if not review:
        for row in result:
            row["support_count"] = len(row["support"])
            row["support"] = row["support"][-3:]
            row["counters"] = row["counters"][-1:]
    return result


def decide(db, args):
    key = label(args.scope), label(args.id)
    if args.reset:
        db.execute("DELETE FROM style_rules WHERE scope=? AND id=?", key)
    else:
        advice = None if args.block else guidance(args.prefer)
        db.execute("INSERT OR REPLACE INTO style_rules VALUES(?,?,?)", (*key, advice))
    return dict(scope=args.scope, id=args.id, reset=args.reset)
