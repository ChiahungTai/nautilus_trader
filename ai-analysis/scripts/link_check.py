#!/usr/bin/env python3
"""docs-zh corpus 連結檢查。

模式：
  check（預設）— 掃 ai-analysis/**/*.md 的 markdown 相對連結，驗證目標存在
  --drift       — 對每個已譯鏡像頁，以其檔頭「最後對齊 `<hash>`」為基準，
                  git diff 該頁對應原文；hash unreachable 時輸出 [MANUAL]
  --drift --en-ref <ref> — 硬 gate：diff 區間改為 <hash>..<ref>，並做
                  README↔EN@ref↔ZH 集合對帳；drifted/manual/missing/orphan
                  任一非零即 exit 1；來源有未提交變更時 fail-closed（exit 2）
  --emit-blobs <ref> — 對每個 ZH 頁輸出其 EN 原文在 ref 的 blob sha（記錄面）

stdlib only；--drift 單獨使用為 advisory（exit code 只反映 check 模式的連結失敗）。
"""

import os
import re
import subprocess
import sys
from collections.abc import Iterator

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AI_DIR = os.path.dirname(SCRIPT_DIR)
REPO_ROOT = os.path.dirname(AI_DIR)
DOCS_ZH = os.path.join(AI_DIR, "docs-zh")

LINK_RE = re.compile(r"\]\(([^)#\s]+?)(?:#[^)]*)?\)")
REF_DEF_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(\S+)\s*$", re.MULTILINE)
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
ALIGNED_RE = re.compile(r"最後對齊\s*`?([0-9a-f]{7,40})")
README_EN_LINK_RE = re.compile(r"\[docs\]\(\.\./docs/([^)#\s]+?)\)")
README_ZH_LINK_RE = re.compile(r"\[譯文\]\(docs-zh/([^)#\s]+?)\)")

# EN 側 universe＝原翻譯 EP 宣告範圍（ep-docs-zh-translation.md「翻譯範圍」）：
# concepts／developer_guide 全量＋how_to 僅 Rust authoring 四檔；
# 排除面（AGENTS/CLAUDE 檔名、assets/tutorials/integrations 目錄名，任何深度）在範圍內仍適用。
EN_SCOPE_DIRS = ("concepts/", "developer_guide/")
EN_SCOPE_HOWTO = (
    "how_to/run_rust_backtest.md",
    "how_to/run_rust_live_trading.md",
    "how_to/write_rust_actor.md",
    "how_to/write_rust_strategy.md",
)
EN_EXCLUDED_FILES = ("AGENTS.md", "CLAUDE.md")
EN_EXCLUDED_DIRS = ("assets", "tutorials", "integrations")


def strip_non_prose(text: str) -> str:
    return INLINE_CODE_RE.sub("", FENCE_RE.sub("", text))


def iter_md_files() -> Iterator[str]:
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
            raw = f.read()
        if raw.count("```") % 2:
            print(f"[WARN] 未配對 code fence（strip 結果不可信，人工檢查）: {os.path.relpath(path, REPO_ROOT)}")
        text = strip_non_prose(raw)
        for match in LINK_RE.finditer(text):
            href = match.group(1)
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            if href.startswith("#"):
                continue
            if href.startswith(("<", ">")):
                continue  # 模板 placeholder（如 <相對路徑>），非真連結
            target = (
                os.path.normpath(os.path.join(REPO_ROOT, href.lstrip("/")))
                if href.startswith("/")
                else os.path.normpath(os.path.join(os.path.dirname(path), href))
            )
            total += 1
            if not os.path.exists(target):
                fails.append(f"{os.path.relpath(path, REPO_ROOT)} -> {href}")
        for match in REF_DEF_RE.finditer(text):
            href = match.group(1)
            if href.startswith(("http://", "https://", "mailto:", "#", "<")):
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(path), href))
            total += 1
            if not os.path.exists(target):
                fails.append(f"{os.path.relpath(path, REPO_ROOT)} [refstyle] -> {href}")
    if fails:
        print(f"[FAIL] {len(fails)} broken link(s) of {total}:")
        for line in fails:
            print(f"  {line}")
        return 1
    print(f"[OK] link_check: {total} link(s) all resolve")
    return 0


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=False
    )


def zh_pages() -> list[str]:
    pages = []
    for dirpath, _dirs, files in os.walk(DOCS_ZH):
        for name in files:
            if name.endswith(".md"):
                pages.append(os.path.join(dirpath, name))
    return sorted(pages)


def scan_drift(end_ref: str) -> tuple[list[str], list[str], int]:
    """對每個 ZH 頁以其檔頭 baseline 跑 git diff <base>..<end_ref>，回傳分類。"""
    drifted, manual, clean = [], [], 0
    for page in zh_pages():
        rel = os.path.relpath(page, DOCS_ZH)
        original = os.path.join(REPO_ROOT, "docs", rel)
        if not os.path.exists(original):
            manual.append(f"{rel}（鏡像路徑無對應原文 docs/{rel}——譯文頁放錯目錄或原文已搬移）")
            continue
        with open(page, encoding="utf-8") as f:
            head = f.read(500)
        aligned = ALIGNED_RE.search(head)
        if not aligned:
            manual.append(f"{rel}（檔頭無『最後對齊』hash）")
            continue
        ref = aligned.group(1)
        result = git("diff", "--name-only", f"{ref}..{end_ref}", "--", original)
        if result.returncode != 0:
            manual.append(f"{rel}（baseline {ref} unreachable，需人工校對）")
        elif result.stdout.strip():
            drifted.append(f"{rel}（vs {ref}）")
        else:
            clean += 1
    return drifted, manual, clean


def print_drift(drifted: list[str], manual: list[str], clean: int) -> None:
    for line in drifted:
        print(f"[DRIFT] 原文已變動，譯文待校對：{line}")
    for line in manual:
        print(f"[MANUAL] {line}")
    print(f"[OK] drift: {clean} clean / {len(drifted)} drifted / {len(manual)} manual")


def drift() -> None:
    if not zh_pages():
        print("[OK] drift: no translated pages yet")
        return
    drifted, manual, clean = scan_drift("HEAD")
    print_drift(drifted, manual, clean)


def verify_ref(ref: str) -> bool:
    return git("rev-parse", "--verify", "--quiet", f"{ref}^{{tree}}").returncode == 0


def en_pages_at(ref: str) -> set[str]:
    """ref 樹下宣告範圍內的 docs/ .md 集合（回傳 docs/ 相對路徑）。"""
    result = git("ls-tree", "-r", "--name-only", ref, "docs/")
    if result.returncode != 0:
        raise RuntimeError(f"git ls-tree {ref} 失敗：{result.stderr.strip()}")
    pages = set()
    for line in result.stdout.splitlines():
        if not line.endswith(".md"):
            continue
        rel = line[len("docs/"):]
        if not rel.startswith(EN_SCOPE_DIRS) and rel not in EN_SCOPE_HOWTO:
            continue
        parts = rel.split("/")
        if any(part in EN_EXCLUDED_DIRS for part in parts[:-1]):
            continue
        if parts[-1] in EN_EXCLUDED_FILES:
            continue
        pages.add(rel)
    return pages


def reconcile(en_pages: set[str]) -> tuple[list[str], list[str], list[str]]:
    """EN@ref ↔ ZH ↔ README 三向集合對帳，回傳 (missing, orphan, readme_bad)。"""
    zh_rels = {os.path.relpath(page, DOCS_ZH) for page in zh_pages()}
    missing = sorted(en_pages - zh_rels)
    orphan = sorted(zh_rels - en_pages)
    with open(os.path.join(AI_DIR, "README.md"), encoding="utf-8") as f:
        raw = f.read()
    readme_bad = []
    for match in README_EN_LINK_RE.finditer(raw):
        rel = match.group(1)
        if rel not in en_pages:
            readme_bad.append(f"EN {rel}（README 指向，EN@ref 無此檔）")
    for match in README_ZH_LINK_RE.finditer(raw):
        rel = match.group(1)
        if rel not in zh_rels:
            readme_bad.append(f"ZH {rel}（README 指向，docs-zh 無此檔）")
    return missing, orphan, readme_bad


def drift_gate(en_ref: str) -> int:
    if not verify_ref(en_ref):
        print(f"[FAIL] en-ref 無法解析：{en_ref}")
        return 2
    dirty = git("status", "--porcelain", "--", "docs/", "ai-analysis/docs-zh/", "ai-analysis/README.md")
    if dirty.stdout.strip():
        print("[FAIL] working tree dirty（docs/、ai-analysis/docs-zh/、ai-analysis/README.md 有未提交變更；硬 gate 只對已提交樹生效）")
        return 2
    drifted, manual, clean = scan_drift(en_ref)
    print_drift(drifted, manual, clean)
    missing, orphan, readme_bad = reconcile(en_pages_at(en_ref))
    for rel in missing:
        print(f"[MISSING] EN 有而 ZH 無譯文：{rel}")
    for rel in orphan:
        print(f"[ORPHAN] ZH 有而 EN@{en_ref} 無對應：{rel}")
    for line in readme_bad:
        print(f"[FAIL] README 索引指向不存在檔案：{line}")
    counts = (len(drifted), len(manual), len(missing), len(orphan))
    if any(counts) or readme_bad:
        print(f"[GATE] exit 1: {counts[0]} drifted / {counts[1]} manual / {counts[2]} missing / {counts[3]} orphan")
        return 1
    print(f"[GATE] exit 0: {counts[0]} drifted / {counts[1]} manual / {counts[2]} missing / {counts[3]} orphan")
    return 0


def emit_blobs(ref: str) -> int:
    if not verify_ref(ref):
        print(f"[FAIL] ref 無法解析：{ref}")
        return 2
    for page in zh_pages():
        rel = os.path.relpath(page, DOCS_ZH)
        en_path = f"docs/{rel}"
        result = git("rev-parse", f"{ref}:{en_path}")
        blob = result.stdout.strip() if result.returncode == 0 else "MISSING"
        print(f"{os.path.relpath(page, REPO_ROOT)}\t{en_path}\t{blob}")
    return 0


def usage(msg: str) -> int:
    print(f"[FAIL] {msg}", file=sys.stderr)
    print("usage: link_check.py [--drift [--en-ref <git-ref>] | --emit-blobs <git-ref>]", file=sys.stderr)
    return 2


def take_flag_value(args: list[str], flag: str) -> tuple[bool, str | None]:
    """回傳 (flag 是否出現, 後隨值)；出現但缺值時值為 None。"""
    if flag not in args:
        return False, None
    i = args.index(flag)
    return True, (args[i + 1] if i + 1 < len(args) else None)


def main() -> int:
    args = sys.argv[1:]
    has_emit, emit_ref = take_flag_value(args, "--emit-blobs")
    has_en_ref, en_ref = take_flag_value(args, "--en-ref")
    drift_mode = "--drift" in args
    if has_emit:
        if drift_mode or has_en_ref:
            return usage("--emit-blobs 為獨立模式，不可與 --drift/--en-ref 併用")
        if not emit_ref:
            return usage("--emit-blobs 需要一個 <git-ref> 參數")
        return emit_blobs(emit_ref)
    if has_en_ref:
        if not drift_mode:
            return usage("--en-ref 僅可與 --drift 併用")
        if not en_ref:
            return usage("--en-ref 需要一個 <git-ref> 參數")
        return drift_gate(en_ref)
    if drift_mode:
        drift()
        return 0
    return check_links()


if __name__ == "__main__":
    sys.exit(main())
