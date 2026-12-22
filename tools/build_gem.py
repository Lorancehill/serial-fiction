"""Build the standalone Gemini instructions from the skill and its references."""

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render():
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    _, body = skill.split("\n---\n", 1)
    sections = []

    def inline(match):
        label, link = match.groups()
        path = (ROOT / link).resolve()
        if ROOT / "references" not in path.parents:
            raise ValueError(f"Unexpected reference: {link}")
        if path not in sections:
            sections.append(path)
        return f'the "{label}" section below'

    body = re.sub(r"\[([^\]]+)\]\((references/[^)]+)\)", inline, body)
    parts = [body.strip()] + [p.read_text(encoding="utf-8").strip() for p in sections]
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on an outdated Gem")
    args = parser.parse_args()
    output = ROOT / "Gemini-Gem.txt"
    content = render()
    if args.check:
        if not output.exists() or output.read_text(encoding="utf-8") != content:
            raise SystemExit("Run python3 tools/build_gem.py to update Gemini-Gem.txt")
    else:
        output.write_bytes(content.encode("utf-8"))
