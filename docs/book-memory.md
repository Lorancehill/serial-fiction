# Your private writing workspace

## What you do

Open a private book folder in a local writing agent with project file access, Python 3.9 or newer, and command execution. For a new book, create the folder from the skill repository once with `python3 tools/new_book.py ../my-book`. It refuses to overwrite an existing folder. Keep a separate folder per book.

Tell the agent what you want. For example:

> Continue the ferry chapter. Look up what the clerk promised, who heard it, and whether the old toll still applies. Save a draft.

> I edited the draft. Accept the file as chapter 17 and update memory.

> Rewrite chapter 12 from the apprentice's viewpoint. Do not let her know anything first disclosed in chapter 13.

The agent handles the commands and records. The author never needs to prepare a data table. If you already have accepted chapters, copy them into `chapters/` as UTF-8 text or Markdown. Use positive numbers such as `0017.md` or `17-ferry.txt`, one chapter per file. Then ask the agent to process the backlog. Files placed here count as approved. Keep drafts and planning notes elsewhere.

## What gets saved

| Location | Meaning |
| --- | --- |
| `chapters/` | Authoritative accepted text, editable in a normal editor. Only direct numbered Markdown and text files are read. |
| `drafts/` | Working copies. Never indexed. |
| `private/*.md` | Optional private intentions, world rules still off page, and possible endings. Only the plans query searches this folder. |
| `.serial-fiction/memory.sqlite3` | Observed chapter snapshots, agent-written summaries, evidence and record revisions. Keep this file with the book. |
| `.serial-fiction/originals/` | Exact byte snapshots retained by snapshots, prepare and accept, including proposed drafts. |
| `.agents/skills/serial-fiction/` | Private copy of the skill, references and local Python helpers. |
| `GEMINI.md` and `AGENTS.md` | Workspace instructions for clients that read them. |

There is no background process, API key, vector service, or installed package. Each local invocation checks current accepted files. The Python helper never calls a model or sends a network request. The writing client may send selected context to its model provider. The database is unencrypted and retains observed old versions, including text removed from the active book. Back up the whole private folder with the tool idle. Ignore rules help prevent accidental Git additions and do not provide access control.

## Under the hood

All examples below run from the book root. The writing agent can run them for you.

```bash
M=.agents/skills/serial-fiction/tools/memory.py
python3 "$M" status
python3 "$M" --limit 3 pending
python3 "$M" extract 863 Nell bell ferry
python3 "$M" --before 863 context Nell bell ferry
python3 "$M" --before 863 find "two knocks"
python3 "$M" --before 863 read 17 --raw
python3 "$M" facts --id T7 --history
python3 "$M" facts --kind relation Nell
python3 "$M" facts --kind relation --subject Nell --target Kit
python3 "$M" facts --kind knowledge --subject Nell
python3 "$M" facts --kind world ferry
python3 "$M" facts --open
python3 "$M" plans ending
python3 "$M" archive 17
```

**Reading.** The context result includes recent valid summaries, the last accepted ending, relevant current states, selected world rules and opening anchors, upcoming or dormant threads, and a few original excerpts. The limit applies per section. Page through facts or search results with `--limit` and `--offset`. Search returns the first matching passage per chapter, ranked by the number of distinct terms and recency. For Chinese phrases split by hard line wraps, opt into find --join-wraps. It matches across a single newline between Chinese characters, preserves original excerpts and locations, and marks a selected wrapped match. It does not join blank paragraphs or indentation. Exact record evidence still requires the literal source, including line breaks. Use read for the rest. Line numbers are one-based. Use the reader-only raw view for spoiler checks. Do not share a full context dump with beta readers.

**Writing.** The agent follows the [record protocol](../references/memory.md). The program rejects stale revisions, missing or ambiguous quotes, duplicate state IDs within a chapter, and unavailable dependencies. Explicit dependencies cite earlier chapters. A later event for the same kind and ID also depends on its previous occurrence. A new event replaces the current value for that ID. Use separate IDs for each direction of a relationship or each independent rule.

**Extraction and preview.** For a selected pending chapter, extract returns the complete accepted text and a bounded context assembled strictly from earlier accepted chapters. The result includes its live revision, previous record token when present, relevant existing IDs and evidence. Private plans, drafts and later chapters are outside the packet. Run record with --check or batch with --check and the same candidate JSON used for a real commit. The helper validates and simulates recording inside a transaction, shows hypothetical coverage and candidate evidence reviews, and rolls back candidate data. A preview may initialize the local memory schema. It does not prove that a quote entails the model's interpretation. Review against the text, then remove --check to write, and recheck status. A later source or record change still requires a fresh extraction.

**Corrections.** An edited chapter immediately remains searchable as prose. Earlier extraction for it is withheld from current results, along with affected recorded dependencies. The queue guides re-reading. A removed file appears in the removed list, and the active timeline uses only surviving chapters. Archive inspection is explicit. An unobserved edit between scans cannot be recovered. To restore a historical passage, have the agent show it first and explicitly accept the restored version.

**Moving to a browser.** Ask your local agent to save a targeted context result and the relevant source passages as a private handoff. Attach only what you want the web client to see. Without local tools the Gem can prepare an updated note for you to save. It cannot maintain the SQLite file by itself.

## Upgrading a book

With the agent idle, keep a backup of the private folder. Copy the new SKILL.md, references and tools/{memory,story_state,manuscript,style,count_chapter}.py into the existing private skill directory. Keep any local customizations. The tool adds [private style tables](author-style.md) on first use and retains existing story records and dependencies. Start tracking future model drafts when the originals are available. Re-extract relevant legacy scenes as needed for dates and reader disclosures. Check status and review after an upgrade. The standalone web Gem uses a handoff.

## The pawnshop

In chapter 3 Xu He hears that her brother died. In chapter 80 readers see him alive. At the pawnshop in chapter 90 she still needs money for his grave. Chapter 130 brings them together. Chapter 131 returns to the sale. Keep the earlier belief when writing the flashback.

These are example events inside separate chapter records. Supply the actual revision, summary and evidence from each chapter. Chapter 3 uses two changes to one proposition.

```json
[
  {"kind":"knowledge","id":"brother","subject":"Xu","scene":1,"at":10,"source":"examiner","stance":"heard","text":"He reported a death.","quote":"Your brother died.","anchor":"report"},
  {"kind":"knowledge","id":"brother","subject":"Xu","scene":2,"at":20,"source":"examiner","stance":"believes","text":"She believes her brother dead.","quote":"She believed him.","anchor":"belief"}
]
```

For chapter 80 record a disclosure, for chapter 90 the sale with its motive, and for chapter 130 the reunion. Each line belongs to its own chapter's events array.

```jsonl
{"kind":"disclosure","id":"brother","scene":1,"text":"Readers see him alive.","quote":"Her brother paid for the tea."}
{"kind":"item","id":"coat","text":"The shopkeeper owns the coat.","quote":"She sold the coat to pay for his grave.","causes":[["3:belief"]],"anchor":"sale"}
{"kind":"knowledge","id":"brother","subject":"Xu","scene":1,"at":70,"source":"reunion","stance":"knows","text":"He survived.","quote":"She recognized her brother."}
```

```bash
python3 "$M" --before 131 perspective --subject Xu --at 40
python3 "$M" --before 131 perspective --reader
python3 "$M" --before 131 perspective --subject Xu --at 71
python3 "$M" --before 3 perspective --subject Xu --scene 2 --at 20
python3 "$M" impact 3:belief
python3 "$M" review
python3 "$M" --before 91 facts --due
```

The first query returns the belief at the sale. The second returns the disclosure. The third returns the reunion. The fourth returns only the report. A holder with an undated event or conflicting latest positions needs review. Missing scene tags are excluded within the cutoff chapter. The tool uses integer order and leaves uncertain dates to the agent. The point-of-view query returns selected records and source quotes for planning. Use raw prose in a fresh session for a blind reading.

An anchor is local to a chapter. Changing its evidence or meaning invalidates its old use. Identical events can survive unrelated prose edits after re-extraction. For a conclusion use supports, for an observed action use causes. In either field, [["3:a","4:b"],["6:c"]] means both a and b together or c alone. An inference loses current status when every path fails. An observed sale keeps its place when its motive fails. Review lists lost paths. Impact previews potential loss before editing. Both follow explicit evidence groups. A full chapter dependency still queues the whole record. Automatic interpretation of unrecorded links remains the agent's responsibility.

## Accepting and recovering text

Use `snapshots 90` before revision to preserve the live bytes. Run `prepare 90 --draft chosen.md` on a complete file inside drafts. Check the returned base and candidate against the author's choice. After approval, run `accept 90 --draft chosen.md --base BASE --candidate HASH` with those exact values. For a saved snapshot replace `--draft chosen.md` in both calls with `--restore HASH`. Treat snapshots as private, including rejected drafts. Use archive to inspect earlier normalized chapter text.

The SQLite writer transaction coordinates helper processes. A new chapter requires a filesystem supporting hard links. A conflicting save or an existing chapter produces a separate proposal in drafts for the author to merge. After any interruption, check the live file, status and review before resuming indexing. An identical retry recognizes accepted content. An external editor can still edit files independently. Avoid creating another name for the same number while accepting a chapter.

## Verification

Run `python3 tests/check.py` from the source repository. The tests create temporary books and check evidence, version conflicts, batch rollback, changed dependencies, historical cutoffs, and Chinese search. The optional [synthetic scale check](../tests/scale_memory.py) runs with `python3 tests/scale_memory.py --full`. It creates 1,100 chapters of 2,250 characters each and records a synthetic event per chapter. It checks a chapter 17 clue before chapter 863, then edits chapter 17 and checks the remaining 1,099 records. These inputs test the storage workflow independently of model accuracy.

For semantic pitfalls in model-extracted clock readings and object identity, see the [evidence semantics evaluation](memory-semantics-evaluation.md). For a real-text regression, see the [public-domain Chinese novel evaluation](real-chinese-evaluation.md). The optional test imports an entire 120-chapter edition and verifies a small manually annotated set; it does not evaluate all model-extracted facts. See [design sources and limitations](memory-research.md).
