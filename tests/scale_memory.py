"""Optional synthetic scale check. All generated books live in a temporary folder."""

import json
import hashlib
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]


def run(root, full=False):
    prefix = [sys.executable, str(ROOT / "tools/memory.py"), "--book", str(root)]

    def command(*args, data=None):
        start = perf_counter()
        raw = subprocess.check_output(prefix + list(args), input=json.dumps(data).encode())
        return json.loads(raw), round(perf_counter() - start, 3)

    chapters = root / "chapters"
    chapters.mkdir()
    term = "\u94dc\u94c3"
    for n in range(1, 1101):
        start = term if n == 17 else str(n)
        body = start + "\u96e8" * (2250 - len(start))
        (chapters / f"{n}.txt").write_text(body, encoding="utf-8")

    status, initial = command("status")
    assert status["accepted"] == status["pending"] == 1100
    entry = dict(kind="thread", id="T17", quote=term, keys=["bell"],
                 status="planted", text="A bell sounds", due=863)
    if full:
        for start in range(1, 1101, 8):
            records = []
            for n in range(start, min(start + 8, 1101)):
                rev = hashlib.sha256((chapters / f"{n}.txt").read_bytes()).hexdigest()[:24]
                event = entry if n == 17 else dict(kind="timeline", id=f"day-{n}",
                                                    quote=str(n), text=f"Day {n}")
                records.append(dict(chapter=n, rev=rev, summary=f"Summary {n}", events=[event]))
            coverage = command("batch", data=records)[0]["coverage"]
        assert coverage["recorded"] == 1100
    else:
        ch = command("read", "17")[0]
        command("record", "17", data=dict(rev=ch["rev"], summary="The bell", events=[entry]))
    before, lookup = command("--before", "863", "context", term)
    assert before["last"] == 862 and before["watch"][0]["chapter"] == 17
    assert before["passages"][0]["chapter"] == 17
    result, search = command("find", term)
    assert result["total"] == 1 and result["results"][0]["chapter"] == 17
    packet, extraction = command("extract", "863", term)
    assert packet["chapter"]["chapter"] == 863
    assert len(packet["chapter"]["body"]) == 2250
    assert packet["prior"]["last"] == 862 and packet["prior"]["watch"][0]["chapter"] == 17
    assert packet["prior"]["recorded"] == (862 if full else 1)
    original = command("read", "17")[0]
    candidate = dict(rev=original["rev"], previous=original["previous"],
                     summary="A preview, not a live record", events=[entry])
    preview, validation = command("record", "17", "--check", data=candidate)
    assert preview["preview"] and not preview["committed"]
    after_preview = command("read", "17")[0]
    assert after_preview["previous"] == original["previous"]
    assert after_preview["record"] == original["record"]
    (chapters / "17.txt").write_text("revised", encoding="utf-8")
    after, revision = command("context", term)
    assert not after["watch"] and not after["passages"] and after["recorded"] == (1099 if full else 0)
    print(json.dumps(dict(chapters=1100, characters=2475000, extracted_records=1100 if full else 1,
                          initial_s=initial, before_863_s=lookup, search_s=search, extract_s=extraction,
                          preview_s=validation, revision_s=revision)))


if __name__ == "__main__":
    with TemporaryDirectory() as name:
        run(Path(name), full="--full" in sys.argv)
