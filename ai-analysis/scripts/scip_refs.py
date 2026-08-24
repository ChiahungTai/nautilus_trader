#!/usr/bin/env python3
r"""scip_refs — rust-analyzer SCIP 索引查詢端（Rust refs/callers 真相源 sidecar）。

定位：CRG graph.db 對「同型別多 impl 同名方法」有同鍵去重漏收（見 graph_audit——
NT 實測 861 顆），受影響符號的 callers 查詢回**假空**。本工具改查 rust-analyzer
生成的 SCIP 索引（type-aware：inherent 與 trait impl 各自獨立 symbol——
`impl#[Type]method().` vs `impl#[Type][Trait]method().`——正是 CRG 缺的消歧），
作為這些符號的 def/refs 真相源。

SCIP 符號形態（查詢匹配涵蓋兩種）：
  impl 方法：`<mod>/impl#[Type]method().`、`<mod>/impl#[Type][Trait]method().`
  trait 宣告位址：`<mod>/<Trait>#method().`（型別以 `#` 為後綴——經 dyn/泛界呼叫
  的引用解析到這顆，漏它＝低報 refs）

索引生成（~8 分鐘牆鐘／268MB／rebase 後重生）：
  mkdir -p ~/.mosaic/code-reality/scip && cd ~/.mosaic/code-reality/scip \\
    && rust-analyzer scip <repo-root>     # 輸出 index.scip 寫在 cwd（非 stdout）
scip_pb2 生成碼**不進 repo**（DO-NOT-EDIT——repo 全域 ruff format 會炸改它）：
  首次執行自動以 grpcio-tools 從本目錄 scip.proto 生成到索引同目錄
  （~/.mosaic/code-reality/scip/scip_pb2.py）；SCIP schema 變更時刪該檔即重生。

用法（注意 --with protobuf——不改 upstream pyproject；首次缺 scip_pb2 時
加 --with grpcio-tools）：
  uv run --with protobuf python ai-analysis/scripts/scip_refs.py EventStoreLifecycle.open
  uv run --with protobuf python ai-analysis/scripts/scip_refs.py open_run
  uv run --with protobuf python ai-analysis/scripts/scip_refs.py --audit   # graph_audit 缺差 → SCIP refs

退出碼：0=有結果｜1=查無｜2=環境錯誤（索引不在/損壞/子進程失敗）。
原型取舍：每次查詢重新解析索引（~40s）——A6 收編時可做常駐/快取。
"""

import argparse
import importlib.util
import json
import re
import subprocess
import sys
import types
from pathlib import Path
from typing import Any


INDEX = Path.home() / ".mosaic" / "code-reality" / "scip" / "index.scip"
REPO_ROOT = Path(__file__).resolve().parents[2]


def _load_pb2() -> types.ModuleType:
    """載入 sidecar scip_pb2（INDEX 同目錄）；缺檔時以 grpcio-tools 從 repo 內 scip.proto 重生。

    grpcio-tools 是選配依賴——僅重生那一刻需要（find_spec 探測）；穩態執行只需
    protobuf。生成碼不進 repo：DO-NOT-EDIT，且 repo 全域 ruff format 會炸改它。
    """
    pb2_path = INDEX.parent / "scip_pb2.py"
    if not pb2_path.exists():
        if importlib.util.find_spec("grpc_tools") is None:
            print(
                "[FAIL] scip_pb2.py 不在且缺 grpcio-tools——本次執行請加 "
                "`--with grpcio-tools`（生成後即不再需要）",
                file=sys.stderr,
            )
            sys.exit(2)
        proto = Path(__file__).resolve().parent / "scip.proto"
        INDEX.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                sys.executable,
                "-m",
                "grpc_tools.protoc",
                f"--proto_path={proto.parent}",
                f"--python_out={INDEX.parent}",
                proto.name,
            ],
            check=True,
        )
    spec = importlib.util.spec_from_file_location("scip_pb2", pb2_path)
    # crash-only：檔案存在（上方已確保）且檔案 spec 必有 loader
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["scip_pb2"] = module
    spec.loader.exec_module(module)
    return module


# Any：protobuf 生成碼（sidecar 動態載入）——外部邊界
scip_pb2: Any = _load_pb2()


def load_index(path: Path) -> scip_pb2.Index:
    """解析索引；損壞/截斷與空索引走環境錯誤（exit 2），不裸 traceback。

    protobuf 無完整性校驗——截斷恰落在 field 邊界時會靜默解析得部分結果
    （假「查無」），故加文件數下限作最小健全性檢查。
    """
    index = scip_pb2.Index()
    try:
        with open(path, "rb") as f:
            index.ParseFromString(f.read())
    except Exception as e:  # DecodeError 等
        print(f"[FAIL] 索引解析失敗（損壞/截斷？）：{e}", file=sys.stderr)
        sys.exit(2)
    if len(index.documents) == 0:
        print("[FAIL] 索引 0 文檔——空或損壞", file=sys.stderr)
        sys.exit(2)
    if len(index.documents) < 100:
        print(
            f"[WARN] 索引僅 {len(index.documents)} 文檔（NT 規模應 ~2400）——可能截斷，結果存疑",
            file=sys.stderr,
        )
    return index


def ln(occ: Any) -> int:
    r = occ.range
    return r[0] + 1 if len(r) >= 2 else -1


def loc(doc_path: str, occ: Any) -> str:
    line = ln(occ)
    return f"{doc_path}:?" if line <= 0 else f"{doc_path}:{line}"


def tail(symbol: str) -> str:
    """`rust-analyzer cargo <crate> <ver> <mod>/descriptor` → descriptor 部分。"""
    parts = symbol.split(" ")
    return parts[-1] if len(parts) > 4 else symbol


def find_defs(index: scip_pb2.Index, query: str) -> dict[str, list[str]]:
    r"""回 {symbol → [file:line...]}——DEF occurrences 中符合查詢者。

    `Type.method`：匹配 impl 變體（marker `[Type]`）**與** trait 宣告位址
    （`Type#method` 形態——漏它會低報 refs）；裸 `name`：任何邊界正確的
    `name().` 結尾（(?<!\\w) 擋掉 my_open/reopen 誤配）。
    """
    if "." in query:
        type_name, method = query.rsplit(".", 1)
        name_pat = re.compile(r"(?<!\w)" + re.escape(method) + r"\(\)\.$")
        marker = f"[{type_name}]"
        trait_decl = re.compile(r"(?<![\w#])" + re.escape(type_name) + r"#")
        match = lambda s: name_pat.search(s) and (marker in s or trait_decl.search(s))  # noqa: E731
    else:
        name_pat = re.compile(r"(?<!\w)" + re.escape(query) + r"\(\)\.$")
        match = name_pat.search
    defs: dict[str, list[str]] = {}
    for d in index.documents:
        for occ in d.occurrences:
            if occ.symbol_roles & 1 and match(occ.symbol):
                defs.setdefault(occ.symbol, []).append(loc(d.relative_path, occ))
    return defs


def find_refs(index: scip_pb2.Index, symbols: set[str]) -> dict[str, list[str]]:
    refs: dict[str, list[str]] = {s: [] for s in symbols}
    for d in index.documents:
        for occ in d.occurrences:
            if occ.symbol in refs and not (occ.symbol_roles & 1):
                refs[occ.symbol].append(loc(d.relative_path, occ))
    return refs


def report(index: scip_pb2.Index, query: str) -> int:
    defs = find_defs(index, query)
    if not defs:
        print(f"[WARN] 查無 DEF：{query}")
        return 1
    refs = find_refs(index, set(defs))
    for symbol in sorted(defs):
        d_list, r_list = defs[symbol], refs[symbol]
        print(f"[OK] {tail(symbol)}")
        for loc_str in d_list:
            print(f"  DEF  {loc_str}")
        print(f"  refs: {len(r_list)} 處（跨檔）")
        for r in r_list[:6]:
            print(f"    {r}")
        if len(r_list) > 6:
            print(f"    ...共 {len(r_list)} 處")
    return 0


def audit_mode() -> int:
    """graph_audit 缺差清單 → 逐符號 SCIP refs——「假 0 callers」的直接解法。

    兩遍式（861 項逐項全掃＝小時級）；歸屬按 (定義檔, 方法名) 雙鍵——
    只按檔過濾會把同檔鄰居的 refs 聯集進來（獨立審查實證：216→138，
    78 項假陽性）。
    """
    try:
        proc = subprocess.run(
            ["uv", "run", "python", str(Path(__file__).parent / "graph_audit.py"), "--json"],
            capture_output=True,
            text=True,
            cwd=REPO_ROOT,
            timeout=600,
            check=False,
        )
    except subprocess.TimeoutExpired:
        print("[FAIL] graph_audit 逾時", file=sys.stderr)
        return 2
    if proc.returncode == 2:
        print(f"[FAIL] graph_audit 環境錯誤：{proc.stderr.strip()}", file=sys.stderr)
        return 2
    try:
        audit = json.loads(proc.stdout)
        missing = audit["missing"]
    except (json.JSONDecodeError, KeyError) as e:
        print(f"[FAIL] graph_audit 輸出異常：{e}", file=sys.stderr)
        return 2

    print(f"[OK] graph_audit 缺差 {len(missing)} 項 → 逐項 SCIP refs 對照：")
    index = load_index(INDEX)

    files_by_name: dict[str, set[str]] = {}  # name → {rel path}
    for m in missing:
        files_by_name.setdefault(m["symbol"], set()).add(
            str(Path(m["file"]).relative_to(REPO_ROOT))
        )
    fn_tail = re.compile(r"(?<!\w)(\w+)\(\)\.$")
    target_symbols: dict[str, tuple[str, str]] = {}  # symbol → (rel, name)
    for d in index.documents:
        for occ in d.occurrences:
            if not (occ.symbol_roles & 1):
                continue
            match = fn_tail.search(occ.symbol)
            if not match:
                continue
            name = match.group(1)
            if name in files_by_name and d.relative_path in files_by_name[name]:
                target_symbols[occ.symbol] = (d.relative_path, name)

    refs_count: dict[str, list[str]] = {s: [] for s in target_symbols}
    for d in index.documents:
        for occ in d.occurrences:
            if occ.symbol in refs_count and not (occ.symbol_roles & 1):
                refs_count[occ.symbol].append(loc(d.relative_path, occ))

    with_refs = 0
    for m in missing:
        rel = str(Path(m["file"]).relative_to(REPO_ROOT))
        r_list = [
            r
            for sym, (d_file, d_name) in target_symbols.items()
            if d_file == rel and d_name == m["symbol"]
            for r in refs_count[sym]
        ]
        if r_list:
            with_refs += 1
        print(f"  {rel}: {m['symbol']}({m['db_count']}/{m['ra_count']}) → SCIP refs {len(r_list)}")
    print(f"[OK] {with_refs}/{len(missing)} 項在 SCIP 有 refs（非零 callers）")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("query", nargs="?", help="Type.method 或裸函數名")
    parser.add_argument("--audit", action="store_true", help="graph_audit 缺差 → SCIP refs 對照")
    args = parser.parse_args()

    if args.audit and args.query:
        print("[FAIL] --audit 與查詢字串互斥", file=sys.stderr)
        return 2
    if not INDEX.exists():
        print(f"[FAIL] 索引不在：{INDEX}（生成命令見 docstring；rebase 後需重生）", file=sys.stderr)
        return 2
    if args.audit:
        return audit_mode()
    if not args.query:
        print("[FAIL] 需提供查詢或 --audit", file=sys.stderr)
        return 2
    return report(load_index(INDEX), args.query)


if __name__ == "__main__":
    sys.exit(main())
