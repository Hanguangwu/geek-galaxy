#!/usr/bin/env python3
"""Strip scraped "精选留言" (featured comment) sections from geekbang docs.

GeekTime course pages embed a comments block that mdBook cannot parse
(<li><p> opened in one HTML block, closed inside a markdown paragraph after a
blank line -> mdBook "pop too far" panic). The body text is unaffected.

The comments block has a uniform shape across ~9350 files:
  start: <div><strong>精选留言（N）</strong></div><ul>
  end:   a line containing </ul>, followed by optional comment debris lines
After </ul> the file may continue with real body (a "## " heading) or the
debris may run to EOF. Both the HTML form and a few "## 精选留言" markdown
heading variants are handled.

Deletion rule:
  - From the start marker, delete until the first later "## " heading.
  - If no such heading exists, delete to end of file.
"""
import argparse
import re
from pathlib import Path

START_RE = re.compile(r"<div><strong>精选留言")
HEADING_RE = re.compile(r"^#{1,4}\s*精选留言")
REAL_HEADING_RE = re.compile(r"^##+ ")


def fix_text(text):
    lines = text.splitlines(keepends=True)
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if START_RE.search(line) or HEADING_RE.match(line.strip()):
            ul = None
            for j in range(i + 1, len(lines)):
                if "</ul>" in lines[j]:
                    ul = j
                    break
            if ul is not None:
                end = len(lines)
                for j in range(ul + 1, len(lines)):
                    if REAL_HEADING_RE.match(lines[j].strip()):
                        end = j
                        break
            else:
                end = i
                for j in range(i + 1, len(lines)):
                    if REAL_HEADING_RE.match(lines[j].strip()):
                        end = j
                        break
                if end == i:
                    end = i + 1
            i = end
            continue
        out.append(line)
        i += 1
    return "".join(out)


def main():
    parser = argparse.ArgumentParser(description="Strip 精选留言 comment sections from markdown files")
    parser.add_argument("--root", default="src")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    root = Path(args.root)
    changed = 0
    for p in sorted(root.rglob("*.md")):
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        fixed = fix_text(text)
        if fixed != text:
            changed += 1
            if args.dry_run:
                print(f"[dry-run] {p}")
            else:
                p.write_text(fixed, encoding="utf-8")
                print(f"fixed {p}")
    print(f"{changed} file(s) changed (dry-run={args.dry_run})")


if __name__ == "__main__":
    main()
