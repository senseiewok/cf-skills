#!/usr/bin/env python3
"""Build the portable forms of a skill: files a person can upload or paste, with no repository and no installer.

    python scripts/make_portable.py            write portable/<skill>/ for every skill listed in SKILLS
    python scripts/make_portable.py --check    write nothing; exit 1 if a file on disk differs from what would be built

For each skill it writes, into portable/<skill>/:

- <skill>.zip            the skill folder, with the folder at the top of the zip (the layout Claude asks for);
- <skill>-flat.zip       the same files with SKILL.md at the top of the zip and no folder above it (the layout
                         Microsoft 365 Copilot asks for);
- <skill>-instructions.txt   one block of plain text for a tool's instructions field: the STANDARD role line, the
                         shared core, the skill's "LONG task" part and the shared silent-check line; at most 7,900
                         characters;
- <skill>-reference.txt  the skill's reference pages joined into one plain file, to attach or upload as knowledge
                         beside the instructions. It holds reference material only; the rules are in the instructions.

The zips leave out tests, caches and maintainer files, and links that point outside the skill folder are rewritten to
full web addresses, so nothing in a zip points at a file that is not in it. Entries are in sorted order with a fixed
date. --check compares what is inside each zip (names and bytes), not the compressed file, so a different zlib
version cannot make it fail.

Standard library only. No network.
"""

from __future__ import annotations

import argparse
import io
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_paste_ready as boxes  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SKILLS_REL = Path(".claude") / "skills"
OUT_REL = Path("portable")
SKILLS = ("cf-qi-team",)
REPO_URL = "https://github.com/senseiewok/cf-skills/blob/main/"
LONG_LIMIT = 7900
SKILL_MD_LIMIT = 20000  # Microsoft's authoring recommendation for SKILL.md, in characters

# Left out of the zips: tests and caches, the parts the boxes are built from, and notes for maintainers.
SKIP_DIRS = {"tests", "__pycache__", ".pytest_cache"}
SKIP_FILES = {"references/paste-parts.md", "references/maintainers.md", "scripts/make_run_chart_sheet.py"}
# Left out of the one-file reference: the boxes (they are instructions), their parts, and maintainer notes.
REFERENCE_SKIP = {"paste-ready.md", "paste-parts.md", "maintainers.md"}
KEEP_DIRS = {"references", "scripts", "assets", "evals"}
KEEP_SUFFIXES = {".md", ".py", ".json", ".xlsx"}
TEXT_SUFFIXES = {".md", ".py", ".json", ".txt", ".yaml", ".yml", ".csv"}
LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
FIXED_DATE = (2026, 1, 1, 0, 0, 0)


class Problem(Exception):
    pass


def skill_files(folder: Path) -> dict:
    """Return {relative posix path: bytes} for the files that go into a zip, with outside links rewritten."""
    files = {}
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(folder).as_posix()
        parts = path.relative_to(folder).parts
        if any(part in SKIP_DIRS or part.startswith(".") for part in parts) or rel in SKIP_FILES:
            continue
        if rel != "SKILL.md" and not (len(parts) > 1 and parts[0] in KEEP_DIRS and path.suffix in KEEP_SUFFIXES):
            continue  # only known folders and file types are published; a stray output file is left out
        data = path.read_bytes()
        if path.suffix == ".md":
            data = rewrite_outside_links(data.decode("utf-8"), folder, path).replace("\r\n", "\n").encode("utf-8")
        elif path.suffix in TEXT_SUFFIXES:
            data = data.replace(b"\r\n", b"\n")
        files[rel] = data
    if "SKILL.md" not in files:
        raise Problem(f"ERROR {folder.name}: no SKILL.md")
    return files


def rewrite_outside_links(text: str, folder: Path, page: Path) -> str:
    """Turn a relative link that leaves the skill folder into a full address in the repository."""
    def fix(match):
        label, target = match.group(1), match.group(2)
        if target.startswith(("http://", "https://", "mailto:", "#")):
            return match.group(0)
        path_part, _, anchor = target.partition("#")
        resolved = (page.parent / path_part).resolve()
        try:
            resolved.relative_to(folder.resolve())
            return match.group(0)
        except ValueError:
            pass
        try:
            in_repo = resolved.relative_to(ROOT.resolve()).as_posix()
        except ValueError:
            raise Problem(f"ERROR {page.name}: link {target} leaves the repository")
        return f"[{label}]({REPO_URL}{in_repo}{'#' + anchor if anchor else ''})"
    return LINK_RE.sub(fix, text)


def check_files(name: str, files: dict) -> None:
    """Fail on anything that would break once the folder is on its own."""
    text = files["SKILL.md"].decode("utf-8")
    if len(text) > SKILL_MD_LIMIT:
        raise Problem(f"ERROR {name}: SKILL.md has {len(text):,} characters; keep it at {SKILL_MD_LIMIT:,} or fewer")
    found = re.search(r"^name:\s*(\S+)\s*$", text, re.M)
    if not found or found.group(1).strip("\"'") != name:
        raise Problem(f"ERROR {name}: the name in SKILL.md must match the folder name")
    for rel, data in files.items():
        if not rel.endswith(".md"):
            continue
        in_fence = False
        for line in data.decode("utf-8").splitlines():
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for match in LINK_RE.finditer(line):
                target = match.group(2)
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                parts = []
                for piece in (Path(rel).parent / target.split("#", 1)[0]).as_posix().split("/"):
                    if piece == "..":
                        if not parts:
                            raise Problem(f"ERROR {name}/{rel}: link {target} points outside the skill folder")
                        parts.pop()
                    elif piece not in ("", "."):
                        parts.append(piece)
                if "/".join(parts) not in files:
                    raise Problem(f"ERROR {name}/{rel}: link {target} points at a file that is not in the zip")


def make_zip(files: dict, prefix: str) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for rel in sorted(files):
            info = zipfile.ZipInfo(prefix + rel, date_time=FIXED_DATE)
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, files[rel])
    return buffer.getvalue()


def long_instructions(name: str, folder: Path) -> str:
    parts_path = folder / "references" / "paste-parts.md"
    text = boxes.read(parts_path)
    parts = boxes.parse_parts(text, f"{name}/references/paste-parts.md")
    found = re.search(r"^## LONG task[ \t]*\n.*?^```text[ \t]*\n(.*?)^```[ \t]*$", text, re.M | re.S)
    if not found or not found.group(1).strip():
        raise Problem(f"ERROR {name}/references/paste-parts.md: no '## LONG task' part in a ```text fence")
    core = boxes.read_core(ROOT)
    out = "\n\n".join((parts["STANDARD role"] + "\n" + core["STANDARD"], found.group(1).strip("\n"), core["CHECK"])) + "\n"
    if len(out) > LONG_LIMIT:
        raise Problem(f"ERROR {name}: the instructions file has {len(out):,} characters; the limit is {LONG_LIMIT:,}")
    return out


def plain(text: str) -> str:
    """Markdown links become plain words, so a single file has no link that leads nowhere."""
    def fix(match):
        label, target = match.group(1), match.group(2)
        return f"{label} ({target})" if target.startswith(("http://", "https://")) else label
    return LINK_RE.sub(fix, text)


def reference_file(name: str, folder: Path) -> str:
    out = [f"{name}: reference pages in one file",
           "",
           "This file holds the reference pages: methods, templates, the run chart count and its limit table, sources.",
           f"The rules that always apply are in {name}-instructions.txt, which goes in the assistant's instructions.",
           "Where a page here says 'box rule 1' to 'box rule 4', it means the four numbered rules at the top of those",
           "instructions; 'QI rule 1' to 'QI rule 11' are the rules of the same names there. If a page here and the",
           "instructions differ, the instructions win. Each part below starts with a line of equals signs.",
           ""]
    pages = sorted(p for p in (folder / "references").glob("*.md") if p.name not in REFERENCE_SKIP)
    if not pages:
        raise Problem(f"ERROR {name}: no reference pages")
    for page in pages:
        out += ["=" * 78, f"PART: {page.name}", "=" * 78, "", plain(boxes.read(page)).strip("\n"), ""]
    return "\n".join(out)


def plan(root: Path = ROOT) -> dict:
    """Return {path: bytes} for every file this script owns."""
    wanted = {}
    for name in SKILLS:
        folder = root / SKILLS_REL / name
        if not folder.is_dir():
            raise Problem(f"ERROR {SKILLS_REL.as_posix()}/{name}: missing")
        files = skill_files(folder)
        check_files(name, files)
        out = root / OUT_REL / name
        wanted[out / f"{name}.zip"] = make_zip(files, name + "/")
        wanted[out / f"{name}-flat.zip"] = make_zip(files, "")
        wanted[out / f"{name}-instructions.txt"] = long_instructions(name, folder).encode("utf-8")
        wanted[out / f"{name}-reference.txt"] = reference_file(name, folder).encode("utf-8")
    return wanted


def unpacked(data: bytes) -> dict:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return {name: archive.read(name) for name in archive.namelist()}


def same(path: Path, data: bytes) -> bool:
    if not path.is_file():
        return False
    on_disk = path.read_bytes()
    if on_disk == data:
        return True
    if path.suffix != ".zip":
        return False
    try:
        return unpacked(on_disk) == unpacked(data)
    except zipfile.BadZipFile:
        return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build the upload and paste forms of a skill. No network.")
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 if a file is out of date")
    args = parser.parse_args(argv)
    try:
        wanted = plan()
    except (Problem, boxes.Problem) as problem:
        print(problem)
        return 1
    stale = [p for p, data in wanted.items() if not same(p, data)]
    if args.check:
        for path in stale:
            print(f"ERROR {path.relative_to(ROOT).as_posix()} is out of date. Run: python scripts/make_portable.py")
        if not stale:
            print("ok")
        return 1 if stale else 0
    for path, data in wanted.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if path in stale:
            path.write_bytes(data)
            print(f"wrote {path.relative_to(ROOT).as_posix()} ({len(data):,} bytes)")
    if not stale:
        print("nothing to write")
    return 0


if __name__ == "__main__":
    sys.exit(main())
