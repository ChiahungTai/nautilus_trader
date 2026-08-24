#!/usr/bin/env python3
"""graph_audit — CRG graph.db 完整度稽核（Rust 側）。

兩層偵測：
  D1 風險掃描（秒級，純文字）：同名方法出現於 ≥2 個 impl 塊的檔案（風險預測）
  D2 對帳（每檔約百毫秒）：rust-analyzer `symbols`（stdin 獨立源）vs graph.db
     Function/Test 節點——每 (file, symbol) 計數比對，DB 少＝被同鍵去重吃掉

背景：CRG `nodes.qualified_name UNIQUE`＋`ON CONFLICT DO UPDATE` 後寫蓋前寫——
Rust 型別的 inherent impl 與 trait impl 同名方法同鍵 `X.method`，前者靜默消失
（head_matches_build 新鮮 ≠ 完整；update 治不了——檔案未變不重 parse）。
根因與證據見 memory（crg-graph-build-node-loss）與 ai-analysis/blueprint/ 治理檔。

用法：
  uv run python ai-analysis/scripts/graph_audit.py            # D1＋D2（風險檔對帳）
  uv run python ai-analysis/scripts/graph_audit.py --all      # 全 crates 對帳（~5 分鐘）
  uv run python ai-analysis/scripts/graph_audit.py --json     # 機器可讀輸出（A3 收編用）
  uv run python ai-analysis/scripts/graph_audit.py --graph PATH  # 覆寫 graph.db 路徑

已知保守偏差（D1 只膨脹風險清單、不漏）：blanket impl（`impl<T> Trait for T`）與
`impl Trait for Vec<X>` 歸到 `T`/`Vec` 名下；`dyn` 型別已處理、泛型路徑追蹤從簡。

退出碼：0=乾淨｜1=發現缺差｜2=環境錯誤（rust-analyzer 未裝／graph.db 不在／
全部檔案 RA 解析失敗——假乾淨防護）
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sqlite3
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_GRAPH = REPO_ROOT / ".code-review-graph" / "graph.db"

# D1 正則（獨立審查三輪迭代後形態——漏配清單見腳本 git history）：
# - 前綴容許 unsafe；泛型段用 [^{]* 吞巢狀 `>`；trait 容許路徑限定 `fmt::Display`
# - for 型容許 `dyn Foo`；縮排 impl（inline mod 內）可匹配（閉合靠縮排對齊）
IMPL_RE = re.compile(
    r"^\s*(?:unsafe\s+)?impl(?:<[^{]*>)?\s+(?:(?:\w+::)*\w+\s+for\s+)?((?:dyn\s+)?[A-Z]\w*)"
)
FN_RE = re.compile(
    r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:const\s+|async\s+|unsafe\s+|extern(?:\s*\"[^\"]*\")?\s+)*fn\s+(\w+)"
)
RA_LABEL_RE = re.compile(r'label: "([^"]*)"')
RA_KIND_RE = re.compile(r"kind: SymbolKind\((\w+)\)")
RA_FN_KINDS = {"Function", "Method"}


def risk_scan(root: Path) -> list[tuple[Path, str, list[str]]]:
    """D1：同名方法出現於 ≥2 個 impl 塊的檔案（不碰 graph）。

    準則是任兩塊碰撞（每方法計「出現於幾個 impl 塊」，≥2 即候選）——不是全體
    交集（會被 Drop 等單方法 impl 清空——kernel.rs 三 impl 實證漏報）。
    impl 閉合偵測＝與 impl 關鍵字同縮排的 `}`；無法閉合時方法歸屬保守膨脹。
    """
    at_risk: list[tuple[Path, str, list[str]]] = []
    for f in sorted(root.rglob("*.rs")):
        impls: list[list] = []  # [type, [fn names], indent]
        cur: list | None = None
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            m = IMPL_RE.match(line)
            if m:
                cur = [m.group(1), [], len(line) - len(line.lstrip())]
                impls.append(cur)
                continue
            if cur is None:
                continue
            stripped = line.strip()
            if stripped == "}":
                if len(line) - len(line.lstrip()) <= cur[2]:
                    cur = None
                continue
            fm = FN_RE.match(line)
            if fm:
                cur[1].append(fm.group(1))
        # 同名方法出現在 ≥2 個 impl 塊＝qualified_name 同鍵候選
        block_counts: dict[str, Counter] = {}
        for entry in impls:
            counts = block_counts.setdefault(entry[0], Counter())
            for name in set(entry[1]):
                counts[name] += 1
        for t, counts in block_counts.items():
            overlap = sorted(n for n, c in counts.items() if c >= 2)
            if overlap:
                at_risk.append((f, t, overlap))
    return at_risk


def ra_symbols(path: Path) -> Counter | None:
    """rust-analyzer stdin 模式：回 (label → fn 計數)；逾時/失敗回 None（不崩潰）。"""
    try:
        proc = subprocess.run(
            ["rust-analyzer", "symbols"],
            input=path.read_bytes(),
            capture_output=True,
            timeout=60,
        )
    except subprocess.TimeoutExpired:
        return None
    counts: Counter = Counter()
    for line in proc.stdout.decode("utf-8", errors="replace").splitlines():
        kind = RA_KIND_RE.search(line)
        if not kind or kind.group(1) not in RA_FN_KINDS:
            continue
        label = RA_LABEL_RE.search(line)
        if label:
            counts[label.group(1)] += 1
    return counts


def db_functions(conn: sqlite3.Connection, path: Path) -> Counter:
    # kind 含 Test——CRG 把 #[test] 函數建為 Test 節點（rust-analyzer 側是
    # Function/Method），漏計會把全部測試函數誤報為缺差
    rows = conn.execute(
        "SELECT name, COUNT(*) FROM nodes WHERE file_path = ? AND kind IN ('Function', 'Test') GROUP BY name",
        (str(path.resolve()),),
    )
    return Counter({name: count for name, count in rows})


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--all", action="store_true", help="對帳全部 .rs（預設僅風險檔）")
    parser.add_argument("--json", action="store_true", help="機器可讀輸出")
    parser.add_argument("--graph", type=Path, default=DEFAULT_GRAPH)
    args = parser.parse_args()

    if shutil.which("rust-analyzer") is None:
        print("[FAIL] rust-analyzer 不在 PATH——rustup component add rust-analyzer", file=sys.stderr)
        return 2
    if not args.graph.exists():
        print(f"[FAIL] graph.db 不存在：{args.graph}（新鮮度指標不保證完整度）", file=sys.stderr)
        return 2

    risk = risk_scan(REPO_ROOT / "crates")
    scope = sorted({f for f, _, _ in risk}) if not args.all else sorted((REPO_ROOT / "crates").rglob("*.rs"))

    try:
        conn = sqlite3.connect(f"{args.graph.resolve().as_uri()}?mode=ro", uri=True)
    except sqlite3.Error as e:
        print(f"[FAIL] graph.db 無法開啟：{e}", file=sys.stderr)
        return 2

    missing: list[dict] = []
    errors: list[str] = []
    total_ra_symbols = 0
    for f in scope:
        ra = ra_symbols(f)
        if ra is None:
            errors.append(f"{f}: rust-analyzer 逾時/失敗（跳過）")
            continue
        total_ra_symbols += sum(ra.values())
        db = db_functions(conn, f)
        for name, ra_count in ra.items():
            db_count = db.get(name, 0)
            if db_count < ra_count:
                missing.append(
                    {"file": str(f), "symbol": name, "ra_count": ra_count, "db_count": db_count}
                )
    conn.close()

    # 假乾淨防護：RA 輸出格式漂移或環境異常時 total 為 0——回 2 而非 0
    if scope and total_ra_symbols == 0:
        print("[FAIL] 全部檔案 rust-analyzer 符號數為 0——輸出格式漂移或環境錯誤", file=sys.stderr)
        return 2

    if args.json:
        print(
            json.dumps(
                {
                    "risk_files": [{"file": str(f), "type": t, "overlap": o} for f, t, o in risk],
                    "audited_files": len(scope),
                    "missing": missing,
                    "errors": errors,
                },
                ensure_ascii=False,
                indent=1,
            )
        )
    else:
        print(f"[OK] D1 風險掃描：{len(risk)} 檔（同名方法 ≥2 impl 塊）")
        print(f"[OK] D2 對帳：{len(scope)} 檔（rust-analyzer vs graph.db，{total_ra_symbols} 符號）")
        for e in errors:
            print(f"[WARN] {e}")
        if missing:
            print(f"[WARN] DB 缺差 {len(missing)} 項（被同鍵去重吃掉——head_matches_build 不反映此項）：")
            by_file: dict[str, list[dict]] = {}
            for m in missing:
                by_file.setdefault(m["file"], []).append(m)
            for f, items in sorted(by_file.items()):
                syms = ", ".join(f"{m['symbol']}({m['db_count']}/{m['ra_count']})" for m in items)
                print(f"  {f}: {syms}")
        else:
            print("[OK] 無缺差")

    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
