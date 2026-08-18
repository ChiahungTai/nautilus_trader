#!/usr/bin/env python3
"""docs-zh corpus 連結檢查。

模式：
  check（預設）— 掃 ai-analysis/**/*.md 的 markdown 相對連結，驗證目標存在
  --drift       — 對每個已譯鏡像頁，以其檔頭「最後對齊 `<hash>`」為基準，
                  git diff 該頁對應原文；hash unreachable 時輸出 [MANUAL]

stdlib only； drift 為 advisory（exit code 只反映 check 模式的連結失敗）。
"""

import os
import re
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AI_DIR = os.path.dirname(SCRIPT_DIR)
REPO_ROOT = os.path.dirname(AI_DIR)
DOCS_ZH = os.path.join(AI_DIR, "docs-zh")

LINK_RE = re.compile(r"\]\(([^)#\s]+?)(?:#[^)]*)?\)")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
ALIGNED_RE = re.compile(r"最後對齊\s*`?([0-9a-f]{7,40})")


def strip_non_prose(text: str) -> str:
    return INLINE_CODE_RE.sub("", FENCE_RE.sub("", text))


def iter_md_files():
    for dirpath, _dirs, files in os.walk(AI_DIR):
        if os.path.relpath(dirpath, AI_DIR).startswith("reports"):
            continue
        for name in files:
            if name.endswith(".md"):
                yield os.path.join(dirpath, name)


def check_links() -> int:
    total = 0
    fails = []
    for path in iter_md_files():
        with open(path, encoding="utf-8") as f:
            text = strip_non_prose(f.read())
        for match in LINK_RE.finditer(text):
            href = match.group(1)
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            if "<" in href or ">" in href:
                continue  # 模板 placeholder（如 <相對路徑>），非真連結
            if not href.startswith((".", "/")):
                continue
            target = (
                os.path.normpath(os.path.join(REPO_ROOT, href.lstrip("/")))
                if href.startswith("/")
                else os.path.normpath(os.path.join(os.path.dirname(path), href))
            )
            total += 1
            if not os.path.exists(target):
                fails.append(f"{os.path.relpath(path, REPO_ROOT)} -> {href}")
    if fails:
        print(f"[FAIL] {len(fails)} broken link(s) of {total}:")
        for line in fails:
            print(f"  {line}")
        return 1
    print(f"[OK] link_check: {total} link(s) all resolve")
    return 0


def drift() -> None:
    pages = []
    for dirpath, _dirs, files in os.walk(DOCS_ZH):
        for name in files:
            if name.endswith(".md"):
                pages.append(os.path.join(dirpath, name))
    if not pages:
        print("[OK] drift: no translated pages yet")
        return
    drifted, manual, clean = [], [], 0
    for page in sorted(pages):
        rel = os.path.relpath(page, DOCS_ZH)
        original = os.path.join(REPO_ROOT, "docs", rel)
        with open(page, encoding="utf-8") as f:
            head = f.read(500)
        aligned = ALIGNED_RE.search(head)
        if not aligned:
            manual.append(f"{rel}（檔頭無『最後對齊』hash）")
            continue
        ref = aligned.group(1)
        result = subprocess.run(
            ["git", "diff", "--name-only", f"{ref}..HEAD", "--", original],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            manual.append(f"{rel}（baseline {ref} unreachable，需人工校對）")
        elif result.stdout.strip():
            drifted.append(f"{rel}（vs {ref}）")
        else:
            clean += 1
    for line in drifted:
        print(f"[DRIFT] 原文已變動，譯文待校對：{line}")
    for line in manual:
        print(f"[MANUAL] {line}")
    print(f"[OK] drift: {clean} clean / {len(drifted)} drifted / {len(manual)} manual")


def main() -> int:
    if "--drift" in sys.argv:
        drift()
        return 0
    return check_links()


if __name__ == "__main__":
    sys.exit(main())
