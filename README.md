# Serial Fiction

An Agent Skill and Gemini Gem for web novel authors. Give readers something to enjoy in today's update, a reason to come back, and details worth noticing on a second read.

> In Chapter 2, a girl taps twice on a table for more tea. An earlier draft called those taps a secret signal between her and her missing brother. You cut that line.
>
> In Chapter 6, someone knocks twice on a door. Can she call out, "Ben?"

She can hope. She can try his name. The two knocks alone can no longer tell her who is outside. [Read the scene and the revision notes.](examples/door.md)

## What it helps with

- **Learn from your edits.** Edit a draft in place and tell the agent which version you accepted. It compares the two texts, files recurring preferences by scene or speaker and retrieves them for later chapters. [See the workflow and examples.](docs/author-style.md)
- **Flashbacks and dramatic irony.** Recover a character's belief at an earlier moment while tracking what readers have seen on the current page. See the [pawnshop example](docs/book-memory.md#the-pawnshop).
- **Safe revisions.** Preview which deductions and motives rely on a passage. Keep the author's file when two versions compete and retain a separate proposal for merging.
- **Long-term book memory.** In a local book workspace, the agent checks accepted chapters, extracts evidence, and retrieves earlier scenes, character knowledge, directed relationships, clues, and world rules. It flags affected records when a source changes.
- **Long serials.** Plan the next arc in detail and keep distant choices open. Bring a moment from the first chapters back in the last chapters with a different outcome. See [The last crossing](examples/last-crossing.md) for a return from chapter 2 to chapter 1,086.
- **Difficult scenes.** When a pivotal reaction feels generic, look up comparable scenes in fiction if search is available. Study the craft and write a new scene grounded in this cast. Try a short sentence where the character's control gives way.

- **Serial pacing.** Pay off the last chapter's promise, make it easy to return after a gap, and keep consecutive chapters from repeating themselves.
- **Names and hidden meanings.** Let a name, habit, or ordinary object carry a second meaning without asking readers to recognize the reference.
- **A hidden throughline.** Give each arc its own goal while earlier choices keep changing the options available at the end.
- **Narrative misdirection.** Test what the prose actually says against what a reader may infer about a voice, an identity, or the order of events.
- **Montage.** Intercut urgent tasks, compress a routine, or place two scenes years apart side by side. Keep physical time and information flow coherent.
- **Foreshadowing.** Trace a reveal to a passage readers actually saw. Revisit conclusions when their setup disappears.
- **Continuity.** Separate private plans, reader evidence, and each character's beliefs. Carry injuries, possessions, promises, and changes in trust across chapters.
- **Voice and atmosphere.** Use the author's edits to learn what a character notices. Turn a familiar sound into dread, grief, or relief by changing what the listener expects.
- **Action.** Keep track of space, timing, occupied hands, and an opponent with a plan. Slow down when someone makes a costly choice.

Read [The Second Line](examples/second-line.md) for a guild trial, a public win, and a name with a quiet historical connection. See [Room Six](examples/room-six.md) for a horror scene and a three-volume plan that keeps the central conflict hidden.

## Get started

Choose the format that matches your client. All formats use the same core writing rules. The local workspace adds persistent memory. The instructions and examples are in English. Ask for prose in your preferred language or supply a manuscript to continue.

### Recommended for a long book

From a clone of this repository, run `python3 tools/new_book.py ../my-book` once with Python 3.9 or newer. Open the new private folder in a local agent with file and command access. Each book has its own folder and SQLite archive. No extra packages, server, or separate model key are required by the helper.

> Continue the ferry story. Check who has the key and what the guard actually knows. Keep this version as a draft.

> I edited the draft. Accept it as chapter 17 and update the book memory.

You can also place existing numbered, accepted text files in `chapters/` and ask the agent to index them. The agent reads the prose and records changes. The local tool checks exact evidence and retrieves records across sessions. It runs on demand and does not watch files in the background. See the [workspace guide](docs/book-memory.md) and [research notes](docs/memory-research.md).

### Gemini Apps custom Skill (web or desktop)

Use the script-free Skill if your Gemini Apps client shows **Customize > Skills**. From a local clone of this repository, run:

```bash
python3 tools/build_gemini_web.py ../serial-fiction-web
```

This creates a new folder containing only `SKILL.md`. In Gemini Apps, go to **Customize > Skills > Create > Upload**, select that Markdown file, upload it without additional files, and create the Skill. In a fresh chat, select `serial-fiction-web` from the `@` menu, or use the Skill's **Use now** action when present. A typed name is not evidence that the Skill was selected. Do not upload the full local repository or any Python helper to this host. UI labels and feature availability differ by client.

For a reversible upgrade, keep the existing Skill and give the new build a distinct name:

```bash
python3 tools/build_gemini_web.py ../serial-fiction-web-trial --name serial-fiction-web-trial
```

Select the new name explicitly. Verify that the client accepts the text and that a real writing request produces a response before replacing an older Skill. Keep the old Skill or an export for rollback until the new one is verified. The script-free build cannot run the local SQLite archive or length counter. Carry the author-approved handoff and relevant text between chats yourself, and keep the canonical book private. See the [desktop compatibility and writing trial](docs/gemini-apps-evaluation.md) for the observed selection and the mixed quality results.

### Gemini on the web: custom Gem

Create a custom Gem in [Gemini](https://gemini.google.com/). Paste the contents of [Gemini-Gem.txt](Gemini-Gem.txt) into the instructions field and save. The file is self-contained. See [Google's guide to custom Gems](https://support.google.com/gemini/answer/15235603?hl=en).

An ordinary web Gem cannot run the local helper just by receiving these instructions. Attach the latest private handoff or a current knowledge file and relevant accepted passages. Ask the Gem to replace the handoff after an edit. Keep the updated file yourself.

### Local agents in an existing project

For a client that discovers project skills under `.agents/skills/`, copy [SKILL.md](SKILL.md) and the entire [references directory](references/) into `.agents/skills/serial-fiction/` in your writing project. When updating, replace both together. See the skill guides for [Antigravity](https://antigravity.google/docs/skills/) and [Gemini CLI](https://geminicli.com/docs/cli/skills/).

From a local clone of this repository, set `book` to an existing writing project. This Bash example stops if the destination already exists.

```bash
book="$HOME/novels/my-book"
dest="$book/.agents/skills/serial-fiction"
test -d "$book" && mkdir -p "$book/.agents/skills" && mkdir "$dest" &&
  cp -R SKILL.md references "$dest/" &&
  mkdir "$dest/tools" &&
  cp tools/{memory,manuscript,story_state,style,count_chapter}.py "$dest/tools/"
```

For memory in an existing private project, designate a `chapters/` directory containing only adopted, numbered chapter files. The Python tools are optional for prose-only work. Keep drafts, private notes, and `.serial-fiction/` outside public version control.

To upgrade an existing installation, back up the private book first. Refresh SKILL.md, references and all five Python files together. The tool reads earlier records in place. See [upgrading a book](docs/book-memory.md#upgrading-a-book).

## Defaults you can override

New full-length web novels aim for more than 1,000 chapters. A full Chinese chapter targets 2,100–2,400 body characters. A shorter brief, an existing book's settings, or an explicit platform counting rule takes precedence. Excerpts and small revisions keep their requested scope.

For a reproducible local estimate, save just the story body, including dialogue, as UTF-8 text. Leave out the title and author notes. From the repository root, run `python3 tools/count_chapter.py chapter.txt`. The counter counts Unicode letters and decimal digits, ignores whitespace and punctuation, and reports the distance from the range. Use `--min` and `--max` to change the range. A publisher may count differently.

The standalone Gem can estimate length without Python. A tool-enabled client can verify it. The instructions do not grant search access. Offline, the assistant uses supplied material and should never claim to have consulted a passage it could not read.

## Try a chapter

**Plan for returning readers**

> The last update stopped when the challenger struck the bell. Show the result early. Readers are here for clever uses of the rules. Give them a win with a cost and let the chapter end quietly.

**Name a recurring character**

> Suggest three names for a courier in a river town. She remembers every debt except the one she owes her sister. Keep the names easy to tell apart. Put the historical sources and possible second readings in a separate private note. Leave her fate open.

**Draft from one image**

> At her father's funeral, a woman's phone lights up. The caller ID says Dad. Her first instinct is to turn the sound off. Write 400 words in close third person. Leave the caller's identity open.

**After your edit**

> This is the version I'm keeping. Which conclusions lost their support? Give me a replacement handoff note. Use my edited lines as a voice sample for this book.

**Pick it up next week**

> Use this handoff and the last page to continue. Write the argument with her aunt. The aunt saw her silence the phone but couldn't see the caller ID.

In local mode, reopen the same book workspace and ask the agent to resume. In handoff mode, bring the note, the previous ending, and the exact passages behind any planned reveal. Keep private answers separate when inviting a blind read. The skill cannot verify chapters it has never seen.

## Project guide

| File | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Task selection and author control |
| [Book memory](references/memory.md) | Local retrieval, evidence checks, revision handling, and browser fallback |
| [Author style](references/style.md) | How the agent compares edits, handles exceptions and retrieves preferences |
| [Names and hidden meanings](references/names.md) | Cast clarity, historical allusions, character traits, and quiet motifs |
| [Continuity and payoff](references/continuity.md) | Evidence, revisions, and reusable handoff notes |
| [Narrative order and misdirection](references/narration.md) | Narrator reliability, dual readings, time jumps, and montage |
| [Scene craft](references/scenes.md) | Dialogue, emotional detail, setting, and action |
| [Research for difficult scenes](references/scene-research.md) | Fiction lookup, source checks, privacy, and original scene construction |
| [Test cases](tests/cases.md) | Prompts for checking behavior across both formats |
| [Research notes](docs/narrative-design.md) | Sources and design decisions behind the narrative techniques |
| [Design sources](docs/sources.md) | Related projects, interviews, and research |

## Contributing

Use fictional examples in issues and pull requests. Include the input, the actual result, and the fact or choice you expected the assistant to preserve. Keep private manuscripts outside this repository.

Edit the skill or its reference files first. Run `python3 tools/build_gem.py` to refresh the Gem, then `python3 tests/check.py` to verify local links and check for drift. Both commands use only the Python standard library. If a native memory or style reference changes, review its script-free adaptation in `tools/gemini_web/` before updating the pinned source hash. The tests build the actual Apps upload folder and verify that it has no executable helpers. Test the relevant prompts separately to assess writing quality. For a reproducible long-form Chinese text regression, see the [public-domain novel evaluation](docs/real-chinese-evaluation.md).

This is an early prototype. Small Gemini trials have been recorded, but its writing quality has not been established by a representative benchmark.

## License

[Apache License 2.0](LICENSE) · [Notice](NOTICE)
