#!/usr/bin/env python3
"""Generate `src/SUMMARY.md` for an mdBook project from the `src/` directory tree.

The folder hierarchy under `src/` is mirrored as an mdBook chapter/section
tree. Only Markdown files are listed; every other file type (`mkdocs.yml`,
`.pages`, images, ...) is ignored, so the summary is always in sync with the
actual content.

Behaviour
---------
* Non-Markdown files are excluded.
* A generic `docs/` subfolder (a common layout for mkdocs-based course
  exports) is unwrapped, so a course's content appears directly under the
  course folder instead of an extra `docs` level.
* A directory's `index.md` (either at the directory level or inside `docs/`)
  becomes the link target of that directory's chapter entry and is not
  repeated as a child item.
* Entries are sorted naturally (`01`, `02`, ..., `10`, `11`) and at each
  level plain files are listed before sub-folders.
* Leading numeric prefixes (e.g. `01 - `, `02-`) are stripped from file
  titles for readability; ordering is preserved by the natural sort.

Usage
-----
    python scripts/generate_summary.py

Writes `src/SUMMARY.md` and prints the number of entries to stdout.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUTPUT = SRC / "SUMMARY.md"
HEADER = "# Summary\n"

MARKDOWN_SUFFIXES = {".md", ".markdown"}
SKIP_NAMES = {"SUMMARY.md"}


def natural_key(name: str) -> list:
    return [
        int(part) if part.isdigit() else part.lower()
        for part in re.split(r"(\d+)", name)
    ]


def is_markdown(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in MARKDOWN_SUFFIXES


def has_markdown_descendant(folder: Path) -> bool:
    return any(is_markdown(child) for child in folder.rglob("*"))


def title_from_stem(stem: str) -> str:
    # Regex is required: strip a leading numeric prefix such as "01 - " / "02-".
    stripped = re.sub(r"^\s*\d+\s*[-–—－.、:：]\s*", "", stem)
    return stripped if stripped else stem


def content_base(folder: Path) -> Path:
    docs = folder / "docs"
    if not docs.is_dir():
        return folder
    own_md = [child for child in folder.iterdir() if is_markdown(child)]
    if not own_md or all(child.name.lower() == "index.md" for child in own_md):
        return docs
    return folder


def find_index(folder: Path) -> Path | None:
    for candidate in (folder / "index.md", folder / "docs" / "index.md"):
        if candidate.is_file():
            return candidate
    return None


def first_markdown(folder: Path) -> Path | None:
    base = content_base(folder)
    candidates = [
        p
        for p in base.iterdir()
        if is_markdown(p) and p.name not in SKIP_NAMES
    ]
    if not candidates:
        return None
    return min(candidates, key=lambda p: natural_key(p.name))


def iter_entries(folder: Path) -> tuple[list[Path], list[Path]]:
    base = content_base(folder)
    files: list[Path] = []
    folders: list[Path] = []
    for child in sorted(base.iterdir(), key=lambda p: natural_key(p.name)):
        if child.is_dir():
            if has_markdown_descendant(child):
                folders.append(child)
        elif is_markdown(child):
            if child.name not in SKIP_NAMES:
                files.append(child)
    files.sort(key=lambda p: natural_key(p.name))
    folders.sort(key=lambda p: natural_key(p.name))
    return files, folders


def relative_link(path: Path) -> str:
    return f"<./{path.relative_to(SRC).as_posix()}>"


def render(folder: Path, level: int, lines: list[str], root: bool = False) -> None:
    indent = "  " * level
    link_target = find_index(folder) or first_markdown(folder)
    files, folders = iter_entries(folder)

    for child in files + folders:
        if child.is_dir():
            if root and not any(is_markdown(p) for p in child.iterdir()):
                # Pure container at the root: mdBook part title (h1 heading).
                lines.extend(["", f"# {child.name}", ""])
                render(child, 0, lines)
            else:
                child_target = find_index(child) or first_markdown(child)
                name = child.name
                if child_target is not None:
                    lines.append(f"{indent}- [{name}]({relative_link(child_target)})")
                else:
                    lines.append(f"{indent}- [{name}]()")
                render(child, level + 1, lines)
        else:
            if link_target is not None and child.resolve() == link_target.resolve():
                # Already linked through the folder's chapter entry.
                continue
            title = title_from_stem(child.stem)
            if root:
                # Prefix chapter: bare link on the root level.
                lines.append(f"[{title}]({relative_link(child)})")
            else:
                lines.append(f"{indent}- [{title}]({relative_link(child)})")


def generate() -> str:
    lines = [HEADER, ""]
    render(SRC, 0, lines)
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate src/SUMMARY.md for mdBook.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit non-zero if src/SUMMARY.md is out of date",
    )
    args = parser.parse_args()

    if not SRC.is_dir():
        print(f"error: source directory not found: {SRC}", file=sys.stderr)
        return 1

    content = generate()
    entry_count = sum(1 for line in content.splitlines() if line.startswith("- ["))

    if args.check:
        existing = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
        if existing != content:
            print(
                f"src/SUMMARY.md is out of date "
                f"(expected {entry_count} entries); run: python scripts/generate_summary.py",
                file=sys.stderr,
            )
            return 1
        print(f"src/SUMMARY.md is up to date ({entry_count} entries).")
        return 0

    OUTPUT.write_text(content, encoding="utf-8", newline="\n")
    print(f"wrote {OUTPUT} ({entry_count} entries).")
    return 0


if __name__ == "__main__":
    sys.exit(main())