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
| `.agents/skills/serial-fiction/` | Private copy of the skill, references, and two local helpers. |
| `GEMINI.md` and `AGENTS.md` | Workspace instructions for clients that read them. |

There is no background process, API key, vector service, or installed package. Each local invocation checks current accepted files. The Python helper never calls a model or sends a network request. The writing client may send selected context to its model provider. The database is unencrypted and retains observed old versions, including text removed from the active book. Back up the whole private folder with the tool idle. Ignore rules help prevent accidental Git additions and do not provide access control.

## Under the hood

All examples below run from the book root. The writing agent can run them for you.

```bash
M=.agents/skills/serial-fiction/tools/memory.py
python3 "$M" status
python3 "$M" --limit 3 pending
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

**Reading.** The context result includes recent valid summaries, the last accepted ending, relevant current states, selected world rules and opening anchors, upcoming or dormant threads, and a few original excerpts. The limit applies per section. Page through facts or search results with `--limit` and `--offset`. Search returns the first matching passage per chapter, ranked by the number of distinct terms and recency. Use read for the rest. Line numbers are one-based. Use the reader-only raw view for spoiler checks. Do not share a full context dump with beta readers.

**Writing.** The agent follows the [record protocol](../references/memory.md). The program rejects stale revisions, missing or ambiguous quotes, duplicate state IDs within a chapter, and unavailable dependencies. Explicit dependencies cite earlier chapters. A later event for the same kind and ID also depends on its previous occurrence. A new event replaces the current value for that ID. Use separate IDs for each direction of a relationship or each independent rule.

**Corrections.** An edited chapter immediately remains searchable as prose. Earlier extraction for it is withheld from current results, along with affected recorded dependencies. The queue guides re-reading. A removed file appears in the removed list, and the active timeline uses only surviving chapters. Archive inspection is explicit. An unobserved edit between scans cannot be recovered. To restore a historical passage, have the agent show it first and explicitly accept the restored version.

**Moving to a browser.** Ask your local agent to save a targeted context result and the relevant source passages as a private handoff. Attach only what you want the web client to see. Without local tools the Gem can prepare an updated note for you to save. It cannot maintain the SQLite file by itself.

## Verification

Run `python3 tests/check.py` from the source repository. The tests create temporary books and check evidence, version conflicts, batch rollback, changed dependencies, historical cutoffs, and Chinese search. The optional [synthetic scale check](../tests/scale_memory.py) runs with `python3 tests/scale_memory.py --full`. It creates 1,100 chapters of 2,250 characters each and records a synthetic event per chapter. It checks a chapter 17 clue before chapter 863, then edits chapter 17 and checks the remaining 1,099 records. These inputs test the storage workflow independently of model accuracy.

See [design sources and limitations](memory-research.md).
