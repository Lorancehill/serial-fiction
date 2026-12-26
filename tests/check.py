"""Validate the standalone skill layout and the repository's local links."""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def check():
    subprocess.run([sys.executable, str(ROOT / "tools/build_gem.py"), "--check"], check=True)
    subprocess.run([sys.executable, str(ROOT / "tests/test_count.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "tests/test_pair_audit.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "tests/test_memory.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "tests/test_gemini_web.py")], check=True)
    for name in ("SKILL.md", "references/continuity.md", "references/scenes.md", "references/narration.md",
                 "references/names.md", "references/memory.md", "Gemini-Gem.txt", "README.md",
                 "LICENSE", "tests/cases.md", "tools/memory.py", "tools/new_book.py",
                 "references/style.md", "tools/style.py", "docs/author-style.md"):
        require((ROOT / name).is_file(), f"Missing file: {name}")
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    header = re.match(r"^---\n(.*?)\n---\n", skill, flags=re.S)
    require(header, "Missing skill front matter")
    fields = dict(re.findall(r"^([\w-]+): +(.+)$", header[1], flags=re.M))
    require(fields.get("name") == "serial-fiction", "Unexpected skill name")
    require(fields.get("description", "").strip(), "Missing description")
    gem = (ROOT / "Gemini-Gem.txt").read_text(encoding="utf-8")
    require(gem.strip() and "references/" not in gem, "Gem must be self-contained")
    for path in (ROOT / "references").rglob("*.md"):
        relative = path.relative_to(ROOT).as_posix()
        require(skill.count(f"]({relative})") == 1, f"Expected one skill link to {relative}")
        chapter = path.read_text(encoding="utf-8").strip()
        require(chapter and gem.count(chapter) == 1, f"Missing or duplicate Gem section: {relative}")
    docs = [ROOT / "SKILL.md", ROOT / "README.md"]
    for folder in ("references", "examples", "docs", "tests"):
        docs.extend((ROOT / folder).rglob("*.md"))
    links = 0
    for doc in docs:
        for target in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            if target.startswith(("https://", "http://", "#")):
                continue
            path = (doc.parent / target.split("#")[0]).resolve()
            exists = path.is_dir() if target.endswith("/") else path.is_file()
            require(ROOT in path.parents and exists, f"{doc.name}: {target}")
            if doc.name == "SKILL.md" or ROOT / "references" in doc.parents:
                require(ROOT / "references" in path.parents,
                        f"Dependency outside installable skill: {target}")
            links += 1
    print(f"OK: {len(docs)} Markdown files, {links} local links, standalone Gem")


if __name__ == "__main__":
    check()
