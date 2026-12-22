# Serial Fiction

An Agent Skill and Gemini Gem for web novel authors. Give readers something to enjoy in today's update, a reason to come back, and details worth noticing on a second read.

> In Chapter 2, a girl taps twice on a table for more tea. An earlier draft called those taps a secret signal between her and her missing brother. You cut that line.
>
> In Chapter 6, someone knocks twice on a door. Can she call out, "Ben?"

She can hope. She can try his name. The two knocks alone can no longer tell her who is outside. [Read the scene and the revision notes.](examples/door.md)

## What it helps with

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

Choose one format. Both use the same writing rules. The instructions and examples are in English. Ask for prose in your preferred language or supply a manuscript to continue.

### Gemini on the web

Create a custom Gem in [Gemini](https://gemini.google.com/). Paste the contents of [Gemini-Gem.txt](Gemini-Gem.txt) into the instructions field and save. The file is self-contained. See [Google's guide to custom Gems](https://support.google.com/gemini/answer/15235603?hl=en).

### Local agents

For a client that discovers project skills under `.agents/skills/`, copy [SKILL.md](SKILL.md) and the entire [references directory](references/) into `.agents/skills/serial-fiction/` in your writing project. When updating, replace both together. See the skill guides for [Antigravity](https://antigravity.google/docs/skills/) and [Gemini CLI](https://geminicli.com/docs/cli/skills/).

From a local clone of this repository, set `book` to an existing writing project. This Bash example stops if the destination already exists.

```bash
book="$HOME/novels/my-book"
dest="$book/.agents/skills/serial-fiction"
test -d "$book" && mkdir -p "$book/.agents/skills" && mkdir "$dest" &&
  cp -R SKILL.md references "$dest/"
```

No scripts or Python packages are needed to write with the skill.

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

Save your accepted chapters and the latest handoff yourself. In a fresh session, bring the note, the previous ending, and the exact passages behind any planned reveal. Keep private answers separate when inviting a blind read. The skill cannot verify chapters it has never seen.

## Project guide

| File | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Task selection and author control |
| [Names and hidden meanings](references/names.md) | Cast clarity, historical allusions, character traits, and quiet motifs |
| [Continuity and payoff](references/continuity.md) | Evidence, revisions, and reusable handoff notes |
| [Narrative order and misdirection](references/narration.md) | Narrator reliability, dual readings, time jumps, and montage |
| [Scene craft](references/scenes.md) | Dialogue, emotional detail, setting, and action |
| [Test cases](tests/cases.md) | Prompts for checking behavior across both formats |
| [Research notes](docs/narrative-design.md) | Sources and design decisions behind the narrative techniques |
| [Design sources](docs/sources.md) | Related projects, interviews, and research |

## Contributing

Use fictional examples in issues and pull requests. Include the input, the actual result, and the fact or choice you expected the assistant to preserve. Keep private manuscripts outside this repository.

Edit the skill or its reference files first. Run `python3 tools/build_gem.py` to refresh the Gem, then `python3 tests/check.py` to verify local links and check for drift. Both commands use only the Python standard library. Test the relevant prompts separately to assess writing quality.

This is an early prototype. Its behavior has not been benchmarked on Gemini.

## License

[Apache License 2.0](LICENSE) · [Notice](NOTICE)
