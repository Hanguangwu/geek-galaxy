#!/usr/bin/env python3
"""清理 src/ 目录，使其可被 mdbook 正常编译。

功能：
1. 递归删除 src/ 下所有名为 mkdocs.yml、index.md 的文件；
2. 在剩下的所有文本文件中，删除「精选留言」所在行及其之后的所有内容
   （该区域包含 <div><strong>精选留言（N）</strong></div><ul> 等 HTML，
   会导致 mdbook 解析报错）。

用法：
    python clean_src.py            # 实际执行
    python clean_src.py --dry-run  # 只打印将要执行的操作，不修改文件
"""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(ROOT, "src")
DELETE_FILES = {"mkdocs.yml", "index.md"}
MARKER = "精选留言"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    dry_run = "--dry-run" in sys.argv
    if not os.path.isdir(SRC_DIR):
        print(f"错误：找不到目录 {SRC_DIR}")
        sys.exit(1)

    deleted, truncated, skipped = [], [], []

    for root, dirs, files in os.walk(SRC_DIR):
        for fname in files:
            path = os.path.join(root, fname)
            rel = os.path.relpath(path, ROOT)

            if fname in DELETE_FILES:
                if dry_run:
                    print(f"[DRY-RUN] 删除 {rel}")
                else:
                    os.remove(path)
                deleted.append(rel)
                continue

            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
            except (UnicodeDecodeError, OSError):
                skipped.append(rel)
                continue

            if MARKER not in content:
                continue

            # 回退到标记所在行的行首再截断，整行移除，
            # 避免残留 `<div><strong>精选留言（15）</strong></div><ul>...` 半行 HTML
            idx = content.find(MARKER)
            line_start = content.rfind("\n", 0, idx) + 1
            new_content = content[:line_start].rstrip() + "\n"

            if new_content == content:
                continue

            if dry_run:
                print(
                    f"[DRY-RUN] 截断 {rel}"
                    f"（{len(content) - len(new_content)} 字符）"
                )
            else:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new_content)
            truncated.append(rel)

    tag = "[DRY-RUN] " if dry_run else ""
    print(f"\n{tag}删除 {len(deleted)}：")
    print("\n".join(f"  - {p}" for p in deleted))
    print(f"{tag}截断 {len(truncated)}：")
    print("\n".join(f"  - {p}" for p in truncated))
    if skipped:
        print(f"{tag}跳过（非 UTF-8 文本）{len(skipped)}：")
        print("\n".join(f"  - {p}" for p in skipped))
    print(
        f"\n{tag}合计：{len(deleted)} 删除，{len(truncated)} 截断，"
        f"{len(skipped)} 跳过"
    )


if __name__ == "__main__":
    main()