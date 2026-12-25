"""Build the script-free Gemini Apps Skill; never include local executable helpers."""

import argparse
import hashlib
import re
from pathlib import Path

from build_gem import ROOT, render as render_gem


# Memory and style have a separate, manual-handoff implementation in this host.
# A source change must be reviewed for its impact on that implementation.
REFERENCE_SHA256 = {
    'memory': '17d08d8f206d573c15c4381eda65456b7e7e4774f544142c988ec1d8db585695',
    'style': '79b218239e932c4923fd8f6513f68464205bbe355cef7185d644c117ff9f8af9',
}

DESCRIPTION = 'Helps authors develop, draft, revise, and audit serialized fiction in Gemini without executable scripts. Prioritizes vivid scenes, character emotion, action continuity, pacing, foreshadowing, causality, and author-controlled story handoffs.'

# Exact changes keep the shared writing guidance in sync and fail on source drift.
REPLACEMENTS = (
    (
        'For an ongoing book, first consult the "Book memory" section below. In a local book workspace, automatically check for new or revised sources, retrieve relevant evidence before writing, and record changes after explicit acceptance. Handle extraction and verification yourself. Without local tools, use the provided text and handoff mode. Never silently promote a draft, a hypothesis, or an author-only secret to established fact.',
        'For an ongoing book, first consult the "Book memory" section below. Use only the provided chapters, accessible attachments and the latest author-approved handoff; retrieve evidence before writing and propose a handoff update only after explicit acceptance. Never silently promote a draft, a hypothesis, or an author-only secret to established fact.',
    ),
    (
        'For drafting, revising, accepting an edit or reviewing personal preferences, follow the "Author style" section below. Recall relevant habits before writing. In local mode, save a snapshot of your draft before the author edits it. Compare the accepted revision and file attributable changes yourself. Keep the output in the format the author requested.',
        'For drafting, revising, accepting an edit or reviewing personal preferences, follow the "Learn from the author\'s revisions" section below. Recall relevant habits before writing. Compare the actual model draft and the author-approved revision when both are available; summarize attributable changes in the private handoff. Keep the output in the format the author requested.',
    ),
    (
        "Count the story body including dialogue, excluding the title, metadata, notes, spaces, and punctuation. Use the author's platform counter if specified. Otherwise count each Unicode letter or decimal digit once. When available, use a counter such as the optional local tools/count_chapter.py on body text. Recheck the final draft after edits. Without a counter, estimate conservatively and avoid claiming an exact count. Keep measurements out of prose.",
        "Count the story body including dialogue, excluding the title, metadata, notes, spaces, and punctuation. Use the author's platform counter if specified. Otherwise count each Unicode letter or decimal digit once. Use the host built-in word or character count if available. Otherwise estimate conservatively, recheck length after edits and do not claim an exact count. Keep measurements out of prose.",
    ),
    (
        '- **Accept a chapter or prepare a handoff.** Use the version the author explicitly adopted. If the change covers one passage, leave unrelated facts intact. In local mode, verify the update and report briefly. Produce a replacement handoff on request or when working without local memory. Do not edit original files without permission or claim unverified persistence.',
        '- **Accept a chapter or prepare a handoff.** Use the version the author explicitly adopted. If the change covers one passage, leave unrelated facts intact. On request or explicit acceptance, produce a replacement handoff based on the accepted text; never claim it was saved across chats. Do not edit original files without permission or claim unverified persistence.',
    ),
    (
        'In handoff mode on acceptance, or whenever requested, produce a compact replacement for the current note. In local mode, use the following as a guide for persistent records and authorized private notes. Carry forward live constraints and unresolved threads. Omit empty sections. At volume boundaries, archive completed threads with chapter references. Keep dormant threads findable by ID, trigger, and source. The author retains the manuscript.',
        'On acceptance or whenever requested, produce a compact replacement for the current handoff. Use the following as a guide. Carry forward live constraints and unresolved threads. Omit empty sections. At volume boundaries, archive completed threads with chapter references. Keep dormant threads findable by ID, trigger, and source. The author retains the manuscript.',
    ),
)


def replace_once(content, old, new):
    if content.count(old) != 1:
        raise ValueError("Gemini Apps adaptation is stale; review the shared instructions")
    return content.replace(old, new, 1)


def render(name="serial-fiction-web"):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        raise ValueError("Use a kebab-case skill name of at most 64 characters")
    content = render_gem().strip()
    for key, expected in REFERENCE_SHA256.items():
        local = (ROOT / "references" / (key + ".md")).read_text(encoding="utf-8").strip()
        if hashlib.sha256(local.encode("utf-8")).hexdigest() != expected:
            raise ValueError(f"Review the manual Gemini Apps adaptation of {key}.md")
        manual = (ROOT / "tools" / "gemini_web" / (key + ".md")).read_text(encoding="utf-8").strip()
        content = replace_once(content, local, manual)
    for old, new in REPLACEMENTS:
        content = replace_once(content, old, new)
    return f"---\nname: {name}\ndescription: {DESCRIPTION}\n---\n\n{content}\n"


def build(destination, name="serial-fiction-web"):
    """Create a new folder containing exactly one uploadable text file."""
    content = render(name)
    destination = Path(destination)
    destination.mkdir(exist_ok=False)
    (destination / "SKILL.md").write_bytes(content.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New folder for the uploadable SKILL.md")
    parser.add_argument("--name", default="serial-fiction-web", help="Distinct name for a reversible trial")
    args = parser.parse_args()
    build(args.destination, args.name)
