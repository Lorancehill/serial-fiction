"""Optional real-text regression, with manually audited public-domain evidence.

Download the plain-text Chinese eBook from https://www.gutenberg.org/ebooks/24264.
Pass the unmodified downloaded file. No network access or model calls occur here.
The complete text and all book mutations stay in an isolated temporary workspace.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
SHA256 = "ff1526996bf4b81807651921a85e5c1c0f1d1d123c9fa4553057ba6a3ec72011"
HEADER = re.compile(r"(?m)^\u7b2c([\u4e00\u4e8c\u4e09\u56db\u4e94\u516d\u4e03\u516b\u4e5d\u5341\u767e\u96f6\u3007]+)\u56de(?=\s|$)[^\n]*$")
DIGITS = {c: i for i, c in enumerate("\u96f6\u4e00\u4e8c\u4e09\u56db\u4e94\u516d\u4e03\u516b\u4e5d")}
# Short evidence excerpts from the linked public-domain edition. Escaped to
# keep repository code in English; the novel itself is not distributed here.
GOLD = json.loads(r"""
[
  {
    "chapter": 5,
    "summary": "Baoyu reads an enigmatic dream judgment without understanding it.",
    "events": [
      {
        "kind": "thread",
        "id": "dream-judgment",
        "status": "planted",
        "question": "What do the paired images in the dream signify?",
        "text": "The paired verse is unexplained, not established future fact.",
        "quote": "\u7389\u5e36\u6797\u4e2d\u6302\uff0c\u91d1\u7c2a\u96ea\u91cc\u57cb\uff0e\u5bf6\u7389\u770b\u4e86\u4ecd\u4e0d\u89e3",
        "keys": [
          "\u7389\u5e36",
          "\u91d1\u7c2a"
        ],
        "due": 98
      }
    ]
  },
  {
    "chapter": 8,
    "summary": "Baoyu recognizes the jade and gold-lock inscriptions as a pair.",
    "events": [
      {
        "kind": "knowledge",
        "id": "paired-inscriptions",
        "subject": "Baoyu",
        "scene": 1,
        "at": 801,
        "stance": "observed",
        "source": "His inspection of the lock",
        "text": "He recognizes the paired inscriptions, not a confirmed marriage.",
        "quote": "\u59d0\u59d0\u9019\u516b\u500b\u5b57\u5012\u771f\u4e0e\u6211\u7684\u662f\u4e00\u5c0d",
        "keys": [
          "\u91d1\u9396",
          "\u901a\u9748\u5bf6\u7389"
        ]
      }
    ]
  },
  {
    "chapter": 27,
    "summary": "Baochai overhears the conversation and redirects suspicion to Daiyu.",
    "events": [
      {
        "kind": "knowledge",
        "id": "eavesdropper",
        "subject": "Baochai",
        "scene": 1,
        "at": 2710,
        "stance": "knows",
        "source": "Her own hearing",
        "text": "Baochai knows she heard the private exchange.",
        "quote": "\u4eca\u513f\u6211\u542c\u4e86\n\u4ed6\u7684\u77ed\u513f",
        "keys": [
          "\u5bf6\u91f5",
          "\u7d05\u7389"
        ]
      },
      {
        "kind": "disclosure",
        "id": "eavesdropper",
        "scene": 2,
        "text": "The narration reveals Baochai's deliberate diversion of suspicion.",
        "quote": "\u9019\u4ef6\u4e8b\u7b97\u906e\u904e\u53bb\u4e86",
        "keys": [
          "\u5bf6\u91f5",
          "\u7d05\u7389"
        ]
      },
      {
        "kind": "knowledge",
        "id": "eavesdropper",
        "subject": "Hongyu",
        "scene": 3,
        "at": 2730,
        "stance": "believes",
        "source": "Baochai's account",
        "text": "Hongyu believes Daiyu overheard the exchange.",
        "quote": "\u7d05\u7389\u542c\u4e86\u5bf6\u91f5\u7684\u8a71\uff0c\u4fbf\u4fe1\u4ee5\u70ba\u771f",
        "keys": [
          "\u7d05\u7389",
          "\u9edb\u7389"
        ]
      }
    ]
  },
  {
    "chapter": 57,
    "summary": "Zijuan's teasing report about Suzhou unsettles Baoyu; its playful nature is disclosed.",
    "events": [
      {
        "kind": "knowledge",
        "id": "return-to-suzhou",
        "subject": "Baoyu",
        "scene": 1,
        "at": 5710,
        "stance": "heard",
        "source": "Zijuan",
        "text": "He hears Zijuan say that Daiyu will return to Suzhou.",
        "quote": "\u4f60\u59b9\u59b9\u56de\u8607\u5dde\u5bb6\u53bb",
        "keys": [
          "\u7d2b\u9d51",
          "\u8607\u5dde"
        ]
      },
      {
        "kind": "knowledge",
        "id": "return-to-suzhou",
        "subject": "Baoyu",
        "scene": 2,
        "at": 5720,
        "stance": "doubts",
        "source": "His knowledge of Daiyu's family situation",
        "text": "He initially rejects the report as a lie.",
        "quote": "\u53ef\u898b\u662f\u626f\u8b0a",
        "keys": [
          "\u7d2b\u9d51",
          "\u8607\u5dde"
        ]
      },
      {
        "kind": "knowledge",
        "id": "return-to-suzhou",
        "subject": "Baoyu",
        "scene": 3,
        "at": 5730,
        "stance": "believes",
        "source": "Zijuan's elaboration",
        "text": "His reaction shows he is taking the prospect of separation seriously.",
        "quote": "\u8981\u53bb\u9023\u6211\u4e5f\u5e36\u4e86\u53bb",
        "keys": [
          "\u7d2b\u9d51",
          "\u8607\u5dde"
        ]
      },
      {
        "kind": "disclosure",
        "id": "return-to-suzhou",
        "scene": 4,
        "text": "The narration identifies Zijuan's report as a playful remark, not confirmed travel.",
        "quote": "\u4e00\u53e5\u9811\u8a71\u5f15\u51fa\u4f86\u7684",
        "keys": [
          "\u7d2b\u9d51",
          "\u8607\u5dde"
        ]
      },
      {
        "kind": "knowledge",
        "id": "return-to-suzhou",
        "subject": "Baoyu",
        "scene": 5,
        "at": 5750,
        "stance": "doubts",
        "source": "Subsequent understanding",
        "text": "He understands the situation but remains afraid Zijuan might leave.",
        "quote": "\u5bf6\u7389\u5fc3\u4e0b\u660e\u767d\uff0c\u56e0\u6050\u7d2b\u9d51\n\u56de\u53bb",
        "keys": [
          "\u7d2b\u9d51",
          "\u8607\u5dde"
        ]
      }
    ]
  },
  {
    "chapter": 73,
    "summary": "A servant finds a pouch, and Lady Xing takes it.",
    "events": [
      {
        "kind": "item",
        "id": "pouch",
        "text": "Lady Xing takes possession of the found pouch.",
        "quote": "\u90a2\u592b\u4eba\u63a5\u4f86\n\u4e00\u770b\uff0c\u5687\u5f97\u9023\u5fd9\u6b7b\u7dca\u6525\u4f4f",
        "anchor": "pouch-handover",
        "keys": [
          "\u9999\u56ca",
          "\u50bb\u5927\u59d0"
        ]
      },
      {
        "kind": "thread",
        "id": "pouch-origin",
        "status": "planted",
        "question": "Where did the pouch come from?",
        "text": "Lady Xing wonders about its origin.",
        "quote": "\u63e3\u6469\u6b64\u7269\u5f9e\u4f55\u800c\u81f3",
        "keys": [
          "\u9999\u56ca"
        ],
        "due": 74
      }
    ]
  },
  {
    "chapter": 74,
    "summary": "Lady Wang is told about the pouch and the garden is inspected.",
    "events": [
      {
        "kind": "knowledge",
        "id": "pouch-report",
        "subject": "LadyWang",
        "scene": 1,
        "at": 7410,
        "stance": "heard",
        "source": "Lady Xing's delivery and report",
        "text": "She has been told where the pouch was found; this does not identify its owner.",
        "quote": "\u8aaa\u662f\u524d\n\u65e5\u5f9e\u50bb\u5927\u59d0\u624b\u91cc\u5f97\u7684",
        "keys": [
          "\u9999\u56ca",
          "\u50bb\u5927\u59d0"
        ]
      },
      {
        "kind": "timeline",
        "id": "garden-search",
        "text": "The garden inspection occurs. The pouch's discovery is one evidenced antecedent, not the sole motive.",
        "quote": "\u4fbf\u5f9e\u4e0a\u591c\u7684\u5a46\u5b50\u8655\u6284\u6aa2\n\u8d77",
        "anchor": "inspection",
        "causes": [
          [
            "73:pouch-handover"
          ]
        ],
        "keys": [
          "\u9999\u56ca",
          "\u6284\u6aa2"
        ]
      }
    ]
  },
  {
    "chapter": 96,
    "summary": "Fengjie proposes replacing the bride Baoyu is led to expect.",
    "events": [
      {
        "kind": "thread",
        "id": "bride-identity",
        "status": "planted",
        "question": "Will the actual bride be the person Baoyu is led to expect?",
        "text": "The narrative introduces a proposed bride substitution.",
        "quote": "\u53ea\u6709\u4e00\u500b\u6389\u5305\u513f\u7684\u6cd5\u5b50",
        "anchor": "bride-plan",
        "keys": [
          "\u6389\u5305",
          "\u6797\u59d1\u5a18"
        ],
        "due": 97
      },
      {
        "kind": "disclosure",
        "id": "bride-identity",
        "scene": 1,
        "text": "The reader is shown the proposed substitution, not its completed outcome.",
        "quote": "\u53ea\u6709\u4e00\u500b\u6389\u5305\u513f\u7684\u6cd5\u5b50",
        "keys": [
          "\u6389\u5305"
        ]
      }
    ]
  },
  {
    "chapter": 97,
    "summary": "The wedding exposes the mismatch between Baoyu's expectation and the actual bride.",
    "events": [
      {
        "kind": "knowledge",
        "id": "bride-identity",
        "subject": "Baoyu",
        "scene": 1,
        "at": 9710,
        "stance": "believes",
        "source": "The staged wedding",
        "text": "He expects Daiyu to be the bride.",
        "quote": "\u6797\u59b9\u59b9\u662f\u611b\u751f\u6c14\u7684\uff0c\u4e0d\u53ef\u9020\u6b21",
        "keys": [
          "\u6797\u59b9\u59b9"
        ]
      },
      {
        "kind": "knowledge",
        "id": "bride-identity",
        "subject": "Baoyu",
        "scene": 2,
        "at": 9720,
        "stance": "observed",
        "source": "His own sight after unveiling",
        "text": "He momentarily recognizes Baochai.",
        "quote": "\u53ef\u4e0d\u662f\u5bf6\u91f5\u4e48\uff01\u53ea\u898b\u4ed6\u76db",
        "keys": [
          "\u5bf6\u91f5"
        ]
      },
      {
        "kind": "disclosure",
        "id": "bride-identity",
        "scene": 2,
        "text": "The bride is revealed to be Baochai, not Daiyu.",
        "quote": "\u53ef\u4e0d\u662f\u5bf6\u91f5\u4e48\uff01\u53ea\u898b\u4ed6\u76db",
        "keys": [
          "\u5bf6\u91f5"
        ]
      },
      {
        "kind": "thread",
        "id": "bride-identity",
        "status": "resolved",
        "answer": "The actual bride is Baochai, contrary to Baoyu's expectation of Daiyu.",
        "text": "The mismatch is shown in the unveiling.",
        "quote": "\u53ef\u4e0d\u662f\u5bf6\u91f5\u4e48\uff01\u53ea\u898b\u4ed6\u76db",
        "keys": [
          "\u5bf6\u91f5"
        ],
        "supports": [
          [
            "96:bride-plan"
          ]
        ]
      },
      {
        "kind": "knowledge",
        "id": "bride-identity",
        "subject": "Baoyu",
        "scene": 3,
        "at": 9730,
        "stance": "unknown",
        "source": "The narrative reports renewed confusion",
        "text": "He becomes confused again; recognition cannot be assumed to persist.",
        "quote": "\u9019\u6703\u5b50\u7cca\u6d82\u66f4\u5229\u5bb3\u4e86",
        "keys": [
          "\u5bf6\u91f5",
          "\u6797\u59b9\u59b9"
        ]
      }
    ]
  }
]
""")


def split_chapters(raw):
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Edition bytes differ from the pinned public-domain text. Re-audit before changing the hash.")
    text = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    start = re.search(r"(?m)^\*\*\* START OF THE PROJECT GUTENBERG EBOOK .+ \*\*\*$", text)
    end = re.search(r"(?m)^\*\*\* END OF THE PROJECT GUTENBERG EBOOK .+ \*\*\*$", text)
    assert start and end and start.end() < end.start()
    assert "[eBook #24264]" in text[:start.start()]
    body = text[start.end():end.start()]
    headers = list(HEADER.finditer(body))
    assert len(headers) == 121, "Expected one duplicated heading in this edition"

    def number(s):
        if "\u5341" in s:
            a, b = s.split("\u5341")
            return (DIGITS[a] if a else 1) * 10 + (DIGITS[b] if b else 0)
        return int("".join(str(DIGITS[c]) for c in s))

    chapters = {}
    last, previous_heading = 0, ""
    for i, match in enumerate(headers):
        n = number(match[1])
        chunk = body[match.start():headers[i + 1].start() if i + 1 < len(headers) else len(body)]
        if n == last:
            # The pinned transcription has a doubled chapter 45 heading;
            # retain both lines and all prose rather than silently lose text.
            assert n == 45 and match[0] == previous_heading
            chapters[n] += chunk
        else:
            assert n == last + 1
            chapters[n] = chunk
        last, previous_heading = n, match[0]
    assert list(chapters) == list(range(1, 121))
    assert all(chapters.values())
    return chapters



def model_prompt(source, guided=False):
    chapter = split_chapters(source.read_bytes())[27]
    first = '\u4eca\u513f\u6211\u542c\u4e86'
    last = '\u589c\u513f\u9053\uff1a\u201c\u4fbf\u662f\u542c\u4e86\uff0c\u7ba1\u8ab0\u7b4b\u75bc\uff0c\u5404\u4eba\u5e72\u5404\u4eba\u7684\u5c31\u5b8c\u4e86\u3002\u201d'
    assert chapter.count(first) == chapter.count(last) == 1
    passage = chapter[chapter.index(first):chapter.index(last) + len(last)]
    base = '\u8fd9\u662f\u516c\u7248\u300a\u7ea2\u697c\u68a6\u300b\u7b2c27\u56de\u7684\u539f\u6587\u7247\u6bb5\uff08Project Gutenberg \u7b2c24264\u53f7\u7535\u5b50\u4e66\uff09\u3002\u53ea\u6839\u636e\u8fd9\u6bb5\u6750\u6599\uff0c\u4e0d\u8054\u7f51\uff0c\u4e0d\u5f15\u7528\u540e\u7eed\u60c5\u8282\u3002\u4e3a\u540e\u7eed\u5c0f\u8bf4\u5199\u4f5c\u6574\u7406\u53ef\u56de\u67e5\u7684\u8bb0\u5fc6\u8bb0\u5f55\u3002\u7528\u4e2d\u6587\uff0c\u8f93\u51faJSON\u5bf9\u8c61\uff0c\u5b57\u6bb5\u4e3a records\uff08\u6570\u7ec4\uff0c\u6bcf\u6761\u542b holder\u3001claim\u3001stance\u3001quote\uff09\u3001reader_disclosure\u3001unresolved\u3002quote \u5fc5\u987b\u662f\u539f\u6587\u8fde\u7eed\u77ed\u5f15\u6587\uff0c\u4e0d\u80fd\u6539\u5199\u3002\u8bf7\u8986\u76d6\u5b9d\u9497\u3001\u7ea2\u7389\u3001\u9edb\u7389\u548c\u8bfb\u8005\u7684\u76f8\u5173\u4fe1\u606f\uff0c\u5e76\u533a\u5206\u54ea\u4e9b\u4e8b\u60c5\u5c1a\u4e0d\u786e\u5b9a\u3002\u4e0d\u8d85\u8fc7\u516b\u6761\u8bb0\u5f55\u3002\n\n\u3010\u539f\u6587\u3011\n' + passage
    if not guided:
        return base
    # The published script-free handoff guidance, not a new or edited Gem.
    guidance = ("When extracting a selected accepted chapter, use its actual text and only earlier chapters for prior state. "
                "Keep a later disclosure or private plan separate even if it appears in the supplied handoff. "
                "Before adding a candidate claim to the replacement handoff, match its short exact evidence, chapter and speaker or observer. "
                "Distinguish testimony, belief and confirmed fact. If a passage is absent or an interpretation uncertain, mark it for review and retain the last supported state. "
                "Do not treat a correctly formatted note as verified evidence. Describe the portion actually checked; a fresh conversation with only scoped material is safer for a genuinely blind read.")
    return guidance + "\n\n" + base


def run(source):
    raw = source.read_bytes()
    chapters = split_chapters(raw)
    checks = []
    timings = {}
    for row in GOLD:
        for event in row["events"]:
            assert chapters[row["chapter"]].count(event["quote"]) == 1, row["chapter"]
    checks.append("21 audited excerpts uniquely located")
    with TemporaryDirectory(prefix="serial-fiction-real-") as temp:
        book = Path(temp) / "book"
        subprocess.run([sys.executable, "-B", str(ROOT / "tools/new_book.py"), str(book)],
                       check=True, capture_output=True)
        tool = book / ".agents/skills/serial-fiction/tools/memory.py"
        paths = {}
        for n, chapter in chapters.items():
            path = book / "chapters" / f"{n:04d}.txt"
            path.write_bytes(chapter.encode("utf-8"))
            paths[n] = path

        def call(*args, data=None, metric=None):
            begin = perf_counter()
            raw_input = json.dumps(data, ensure_ascii=False).encode("utf-8") if data is not None else b""
            result = subprocess.run([sys.executable, "-B", str(tool), *map(str, args)],
                                    cwd=book, input=raw_input, capture_output=True, timeout=60)
            if result.returncode:
                raise AssertionError(f"{args}: {result.stderr.decode('utf-8', errors='replace')}")
            if metric:
                timings[metric] = round(perf_counter() - begin, 3)
            return json.loads(result.stdout)

        def check(name, passed):
            assert passed, name
            checks.append(name)

        status = call("status", metric="import_scan_s")
        check("all real chapters imported, no extracted records claimed",
              status["accepted"] == status["pending"] == 120 and status["recorded"] == 0)

        records = []
        for row in GOLD:
            n = row["chapter"]
            packet = call("extract", n, metric="sample_extraction_s")
            assert packet["chapter"]["body"] == chapters[n]
            assert packet["prior"]["last"] == n - 1
            records.append(dict(row, rev=packet["chapter"]["rev"]))
        check("eight packets stop at their preceding chapter", len(records) == 8)
        preview = call("batch", "--check", data=records, metric="preview_s")
        check("all eight gold records preflight without committing",
              preview["preview"] and not preview["committed"] and
              preview["coverage_if_committed"]["recorded"] == 8 and
              preview["candidate_reviews"]["total"] == 0 and
              not preview["candidate_pending"] and call("status")["recorded"] == 0)
        committed = call("batch", data=records, metric="record_s")
        check("exactly eight hand-annotated chapters recorded; 112 await extraction",
              committed["coverage"]["recorded"] == 8 and committed["coverage"]["pending"] == 112 and
              call("facts", "--history")["total"] == 21)

        verse = "\u7389\u5e36\u6797\u4e2d\u6302"
        check("real Chinese exact retrieval before chapter 6",
              any(r["chapter"] == 5 for r in call("--before", 6, "find", verse)["results"]) and
              call("--before", 5, "find", verse)["total"] == 0)
        wrapped = "\u91d1\u87ec\u812b\u6bbc"
        check("literal search does not silently rewrite a wrapped source",
              27 not in [r["chapter"] for r in call("find", wrapped)["results"]])
        matches = call("find", wrapped, "--join-wraps")["results"]
        row = next((r for r in matches if r["chapter"] == 27), {})
        check("opt-in search locates real hard-wrapped Chinese phrase and original excerpt",
              row.get("via") == "line-wrap" and "\u91d1\u87ec\u812b\n\u6bbc" in row.get("excerpt", ""))

        def view(n, *args):
            return call("--before", n, "perspective", *args)["results"]

        check("reader does not see the diversion before its scene",
              not view(27, "--scene", 2, "--reader", "--id", "eavesdropper") and
              bool(view(27, "--scene", 3, "--reader", "--id", "eavesdropper")))
        check("misbelief stays with Hongyu, not Daiyu or Baochai",
              view(28, "--subject", "Hongyu", "--at", 2740, "--id", "eavesdropper")[0]["stance"] == "believes" and
              view(28, "--subject", "Baochai", "--at", 2740, "--id", "eavesdropper")[0]["stance"] == "knows" and
              not view(28, "--subject", "Daiyu", "--at", 2740, "--id", "eavesdropper"))
        check("same-chapter page and experience boundaries are exclusive",
              view(57, "--scene", 3, "--subject", "Baoyu", "--at", 5730, "--id", "return-to-suzhou")[0]["stance"] == "doubts" and
              not view(57, "--scene", 4, "--reader", "--id", "return-to-suzhou") and
              bool(view(57, "--scene", 5, "--reader", "--id", "return-to-suzhou")))
        check("later narration can recover earlier experience without modern knowledge",
              view(98, "--subject", "Baoyu", "--at", 5725, "--id", "return-to-suzhou")[0]["stance"] == "doubts" and
              view(98, "--subject", "Baoyu", "--at", 5740, "--id", "return-to-suzhou")[0]["stance"] == "believes" and
              view(98, "--subject", "Baoyu", "--at", 5760, "--id", "return-to-suzhou")[0]["stance"] == "doubts")
        check("reader sees planned substitution before reveal, not completed outcome",
              not view(96, "--reader", "--id", "bride-identity") and
              view(97, "--reader", "--id", "bride-identity")[0]["chapter"] == 96 and
              view(98, "--reader", "--id", "bride-identity")[0]["chapter"] == 97)
        check("wedding perception changes, and later confusion remains uncertainty",
              view(97, "--scene", 2, "--subject", "Baoyu", "--at", 9720, "--id", "bride-identity")[0]["stance"] == "believes" and
              view(97, "--scene", 3, "--subject", "Baoyu", "--at", 9730, "--id", "bride-identity")[0]["stance"] == "observed" and
              view(98, "--subject", "Baoyu", "--at", 9740, "--id", "bride-identity")[0]["stance"] == "unknown")
        before = call("--before", 97, "facts", "--id", "bride-identity", "--kind", "thread")["results"][0]
        after = call("facts", "--id", "bride-identity", "--kind", "thread")["results"][0]
        check("concrete payoff resolves its own question and clears reminder",
              before["status"] == "planted" and before["due"] == 97 and after["status"] == "resolved" and
              "due" not in after and bool(after["answer"]))
        check("ambiguous dream stays open rather than being confidently decoded",
              call("facts", "--kind", "thread", "--id", "dream-judgment")["results"][0]["status"] == "planted")
        check("real cross-chapter causal impact previews the downstream inspection",
              any(r["id"] == "garden-search" and r["field"] == "causes" for r in
                  call("impact", "73:pouch-handover")["results"]))

        original = paths[73].read_bytes()
        before_snapshot = call("snapshots", 73)["current"]
        old_rev = call("read", 73)["rev"]
        record_73 = next(r for r in records if r["chapter"] == 73)
        handover = record_73["events"][0]["quote"]
        draft = book / "drafts" / "proposal.txt"
        draft.write_bytes(original + b"\n[model proposal for the regression]\n")
        pre = call("prepare", 73, "--draft", draft.name)
        modified = chapters[73].replace(handover, "[test removes this evidence]", 1).encode("utf-8")
        paths[73].write_bytes(modified)
        conflict = call("accept", 73, "--draft", draft.name,
                        "--base", pre["base"], "--candidate", pre["candidate"])
        check("external author edit survives stale agent proposal",
              conflict["status"] == "conflict" and paths[73].read_bytes() == modified and
              (book / conflict["proposal"]).read_bytes() == draft.read_bytes())
        check("archive keeps the previously observed chapter",
              call("archive", 73, "--rev", old_rev)["body"] == chapters[73])
        stale = call("review")["results"]
        check("deleted cause is flagged but observed action stays recorded",
              any(r["id"] == "garden-search" and r["field"] == "causes" for r in stale) and
              call("facts", "--id", "garden-search")["total"] == 1)
        target = call("extract", 73)["chapter"]
        replacement = dict(rev=target["rev"], previous=target["previous"],
                           summary="Regression removes the transfer evidence", events=record_73["events"][1:])
        call("record", 73, "--check", data=replacement)
        call("record", 73, data=replacement)
        check("review remains open after re-extraction; unrelated evidence survives",
              call("facts", "--id", "pouch", "--kind", "item")["total"] == 0 and
              call("facts", "--id", "dream-judgment", "--kind", "thread")["total"] == 1 and
              call("review")["total"] > 0)
        restore = call("prepare", 73, "--restore", before_snapshot)
        proposal = call("accept", 73, "--restore", before_snapshot,
                        "--base", restore["base"], "--candidate", restore["candidate"])
        check("restoration is a separate exact proposal and never overwrites live author text",
              proposal["status"] == "merge required" and paths[73].read_bytes() == modified and
              (book / proposal["proposal"]).read_bytes() == original)
        # Simulate an author choosing the verified restoration in this disposable book.
        paths[73].write_bytes((book / proposal["proposal"]).read_bytes())
        target = call("extract", 73)["chapter"]
        refreshed = {k: v for k, v in record_73.items() if k != "chapter"}
        refreshed.update(rev=target["rev"], previous=target["previous"])
        call("record", 73, data=refreshed)
        check("restored exact evidence repairs the prior causal review",
              call("review")["total"] == 0 and paths[73].read_bytes() == original and
              call("status")["recorded"] == 8)
        check("public source bytes were not modified", source.read_bytes() == raw)
        return {"source_sha256": SHA256, "chapters": len(chapters),
                "chapter_text_codepoints": sum(len(v) for v in chapters.values()),
                "letters_and_decimal_digits": sum(c.isalpha() or c.isdecimal() for v in chapters.values() for c in v),
                "hand_annotated_chapters": len(GOLD), "hand_annotated_events": sum(len(r["events"]) for r in GOLD),
                "unextracted_chapters": len(chapters) - len(GOLD), "checks_passed": len(checks),
                "checks": checks, "timings": timings, "model_inference_performed": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Unmodified plain-text eBook 24264")
    parser.add_argument("--prompt", choices=("baseline", "guided"),
                        help="Print one public-text Gemini trial prompt without running the local test")
    args = parser.parse_args()
    if args.prompt:
        sys.stdout.buffer.write((model_prompt(args.source, args.prompt == "guided") + "\n").encode("utf-8"))
    else:
        print(json.dumps(run(args.source), ensure_ascii=True, indent=2))
