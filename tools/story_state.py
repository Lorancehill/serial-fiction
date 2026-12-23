"""Versioned evidence, plot questions, and scene-specific views."""

import hashlib
import json
import re

CLOSED = {"resolved", "retired"}
STANCES = {"observed", "heard", "believes", "doubts", "knows", "suspects", "denies", "unknown"}


def identity(event):
    return (event["kind"], event["id"], event.get("subject"), event.get("target"))


def validate_event(event, n, body):
    kind = event["kind"]
    if "scene" in event and (type(event["scene"]) is not int or event["scene"] < 1):
        raise ValueError("Expected a positive scene number")
    if "at" in event and type(event["at"]) is not int:
        raise ValueError("Use an integer for story order or omit it")
    if "stance" in event and (kind != "knowledge" or not isinstance(event["stance"], str)
                              or event["stance"] not in STANCES):
        raise ValueError("Invalid knowledge stance")
    for key in ("source", "reason", "answer", "question", "setup", "import_reason"):
        if key in event:
            value = event[key]
            if not isinstance(value, str) or not value.strip() or len(value) > 500:
                raise ValueError(f"Invalid {key}")
            if key != "source" and kind != "thread":
                raise ValueError(f"{key} belongs to a thread")
    if kind == "knowledge" and "stance" in event and "source" not in event:
        raise ValueError("Give the source of this perspective")
    if kind == "thread":
        if "setup" in event and (body.count(event["setup"]) != 1 or
                                 body.index(event["setup"]) >= body.index(event["quote"])):
            raise ValueError("A local setup needs a unique earlier quote")
        if "reopen" in event and type(event["reopen"]) is not bool:
            raise ValueError("Use a boolean reopen flag")
    elif "reopen" in event:
        raise ValueError("Only a thread can reopen")
    if "anchor" in event:
        anchor = event["anchor"]
        if not isinstance(anchor, str) or not re.fullmatch(r"[^:\s]{1,100}", anchor):
            raise ValueError("Use a short anchor without whitespace or colons")
    for field in ("supports", "causes"):
        if field not in event:
            continue
        groups = event[field]
        if not isinstance(groups, list) or not groups:
            raise ValueError("Expected one or more evidence groups")
        for group in groups:
            if not isinstance(group, list) or not group:
                raise ValueError("Expected a nonempty group of earlier anchors")
            for ref in group:
                if not isinstance(ref, str) or not re.fullmatch(r"[1-9][0-9]{0,8}:[^:\s]{1,100}", ref):
                    raise ValueError("Use chapter:anchor references")
                if int(ref.split(":")[0]) >= n:
                    raise ValueError("Evidence links must point to earlier chapters")


def validate_thread(event, previous):
    status = event["status"]
    if "mention_only" in event and type(event["mention_only"]) is not bool:
        raise ValueError("Use a boolean mention_only flag")
    if event.get("mention_only") and (not previous or status != previous["status"]):
        raise ValueError("A mention must preserve the existing status")
    if event.get("import_reason"):
        if previous or status not in ("developed", "partial"):
            raise ValueError("Only import a missing history as developed or partial")
    elif not previous:
        if status != "planted" and not (status == "resolved" and event.get("setup") and event.get("answer")):
            raise ValueError("Unknown thread. Check its ID or supply a same-chapter setup and answer.")
    elif previous["status"] in CLOSED:
        if not event.get("reopen") or not event.get("reason") or status in CLOSED:
            raise ValueError("A closed thread needs an explicit reopening and reason")
    elif status == "planted" and not event.get("mention_only"):
        raise ValueError("Already planted. Advance the existing question.")
    if event.get("reopen") and (not previous or previous["status"] not in CLOSED):
        raise ValueError("Only closed threads can reopen")
    if previous and previous.get("question") and event.get("question", previous["question"]) != previous["question"]:
        raise ValueError("Keep one question per thread ID")
    if status == "resolved" and previous:
        if (previous.get("question") or event.get("question")) and not event.get("answer"):
            raise ValueError("Explain how the quoted passage answers this question")
        if previous["quote"] == event["quote"] and not event.get("answer"):
            raise ValueError("A repeated mention needs an explanation of the payoff")


def thread_view(item, previous):
    if previous:
        if "import_reason" in previous:
            item.setdefault("import_reason", previous["import_reason"])
        if "question" in previous:
            item.setdefault("question", previous["question"])
        if previous["status"] not in CLOSED and "due" in previous:
            item.setdefault("due", previous["due"])
    if item["status"] in CLOSED or item.get("due") is None:
        item.pop("due", None)
    item["last_advanced"] = item["chapter"]
    if previous and item.get("mention_only"):
        item["last_advanced"] = previous["last_advanced"]


def pin_links(events, anchors):
    pins = {}
    for event in events:
        for field in ("supports", "causes"):
            for group in event.get(field, []):
                for ref in group:
                    if ref not in anchors:
                        raise ValueError(f"Missing or stale evidence {ref}")
                    pins[ref] = anchors[ref]
    return pins


def evaluate(event, n, pins, anchors, issues):
    """Keep observed actions visible when only their recorded reason fails."""
    supported = True
    for field in ("supports", "causes"):
        groups = event.get(field, [])
        if not groups:
            continue
        lost = [group for group in groups if any(
            ref not in anchors or anchors[ref] != pins.get(ref) for ref in group)]
        if lost:
            complete_loss = len(lost) == len(groups)
            issues.append(dict(chapter=n, id=event["id"], kind=event["kind"], quote=event["quote"],
                               field=field, lost=lost, alternative_survives=not complete_loss))
            if complete_loss and field == "supports":
                supported = False
    if supported and "anchor" in event:
        raw = json.dumps(event, sort_keys=True, ensure_ascii=False).encode()
        anchors[f"{n}:{event['anchor']}"] = hashlib.sha256(raw).hexdigest()
    return supported


def impact(book, refs):
    """Preview downstream evidence loss in chapter order without changing a record."""
    missing = set(refs)
    if missing.difference(book.anchors):
        raise ValueError("Select existing valid chapter:anchor references")
    results = []
    for row in book.events:
        n = row["chapter"]
        pins = book.notes[n][2].get("pins", {})
        for field in ("supports", "causes"):
            live = [group for group in row.get(field, []) if all(
                ref in book.anchors and book.anchors[ref] == pins.get(ref) for ref in group)]
            lost = [group for group in live if missing.intersection(group)]
            if not lost:
                continue
            survives = len(lost) < len(live)
            results.append(dict(chapter=n, line=row["line"], id=row["id"], field=field,
                                lost=lost, alternative_survives=survives, quote=row["quote"]))
            if field == "supports" and not survives and "anchor" in row:
                missing.add(f"{n}:{row['anchor']}")
    return results


def perspective(book, args):
    """Select only earlier disclosures, then reconstruct each holder's experience."""
    if args.before is None:
        raise ValueError("Use --before N for a perspective")
    if args.scene is not None and args.scene < 1:
        raise ValueError("Use a positive scene")
    if args.subject and args.at is None:
        raise ValueError("Supply --at for a character's story order")
    if args.reader and args.at is not None:
        raise ValueError("Reader disclosures use page order")
    by_topic = {}
    for row in book.events:
        if args.reader:
            if row["kind"] != "disclosure":
                continue
        elif row["kind"] != "knowledge" or row["subject"] != args.subject:
            continue
        if args.id and row["id"] != args.id:
            continue
        if row["chapter"] == args.before and (not args.scene or row.get("scene", args.scene) >= args.scene):
            continue
        by_topic.setdefault(row["id"], []).append(row)
    selected, unknown = [], []
    for (kind, topic, subject, _), n in book.incomplete.items():
        if n >= args.before or (args.id and topic != args.id):
            continue
        if (args.reader and kind == "disclosure") or (
                kind == "knowledge" and subject == args.subject):
            by_topic.pop(topic, None)
            unknown.append(dict(id=topic, reason="review changed evidence"))
    for topic, rows in by_topic.items():
        if args.reader:
            selected.append(rows[-1])
            continue
        if any("at" not in row for row in rows):
            unknown.append(dict(id=topic, reason="undated evidence"))
            continue
        visible = [row for row in rows if row["at"] < args.at]
        if not visible:
            continue
        last = max(row["at"] for row in visible)
        latest = [row for row in visible if row["at"] == last]
        if len(latest) > 1:
            unknown.append(dict(id=topic, reason="ambiguous story order"))
        else:
            selected.append(latest[0])
    selected.sort(key=lambda row: (row["chapter"], row.get("scene", 0)), reverse=True)
    return dict(results=selected[args.offset:args.offset + args.limit], total=len(selected),
                evidence_reviews=len(book.issues),
                offset=args.offset, review=unknown, pending=len(book.pending), removed=len(book.missing))
