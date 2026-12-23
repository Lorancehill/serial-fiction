"""Prepare byte-exact private snapshots and publish without clobbering a file."""

import hashlib
import os
import re
import tempfile
from pathlib import Path


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def text_revision(body):
    return digest(body.encode("utf-8"))[:24]


def folder(path):
    if path.is_symlink():
        raise ValueError("Expected a local directory")
    path.mkdir(mode=0o700, exist_ok=True)
    return path


def put_once(path, raw):
    """Link a complete temporary file. An existing destination always wins."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            temporary.unlink()
            raise
    try:
        try:
            os.link(temporary, path)
        except FileExistsError:
            if path.is_symlink() or not path.is_file() or path.read_bytes() != raw:
                raise ValueError("Destination changed. Keep both files and prepare again.")
        if os.name == "posix":
            fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    finally:
        temporary.unlink()


def snapshot(root, n, raw):
    directory = folder(folder(root / ".serial-fiction" / "originals") / str(n))
    key = digest(raw)
    put_once(directory / key, raw)
    return key


def snapshots(root, n, paths):
    if not 0 < n < 10**9:
        raise ValueError("Invalid chapter")
    current = snapshot(root, n, paths[n].read_bytes()) if n in paths else None
    directory = folder(folder(root / ".serial-fiction" / "originals") / str(n))
    keys = [p.name for p in directory.iterdir() if re.fullmatch("[a-f0-9]{64}", p.name)]
    return dict(chapter=n, current=current, snapshots=sorted(keys))


def adopt(root, args, paths):
    """Called under the per-book SQLite writer transaction."""
    n = args.chapter
    if not 0 < n < 10**9:
        raise ValueError("Invalid chapter")
    drafts = folder(root / "drafts")
    if args.draft:
        name = Path(args.draft)
        if name.name != args.draft or name.suffix.lower() not in (".md", ".txt"):
            raise ValueError("Use a single file name inside drafts/")
        source = drafts / name
    elif args.restore and re.fullmatch("[a-f0-9]{64}", args.restore):
        source = folder(folder(root / ".serial-fiction" / "originals") / str(n)) / args.restore
    else:
        raise ValueError("Supply a draft or a snapshot digest")
    if source.is_symlink() or not source.is_file():
        raise ValueError("Missing or unsafe source")
    raw = source.read_bytes()
    if not raw.decode("utf-8-sig").strip():
        raise ValueError("Empty candidate")
    proposed = digest(raw)
    if args.restore and proposed != args.restore:
        raise ValueError("Snapshot changed")
    target = paths.get(n)
    base = snapshot(root, n, target.read_bytes()) if target else "new"
    result = dict(chapter=n, base=base, candidate=proposed)
    if args.command == "prepare":
        snapshot(root, n, raw)
        return result
    if proposed != args.candidate:
        raise ValueError("Draft changed. Prepare and confirm the latest version.")
    if base == proposed:
        return dict(result, status="already accepted")
    if base != args.base or target:
        proposal = drafts / f"{n:04d}-{proposed}.md"
        put_once(proposal, raw)
        return dict(result, status="conflict" if base != args.base else "merge required",
                    proposal=str(proposal.relative_to(root)))
    snapshot(root, n, raw)
    put_once(root / "chapters" / f"{n:04d}.md", raw)
    return dict(result, status="created")
