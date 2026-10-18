#!/usr/bin/env python3
"""docs-zh B 類譯名機械 gate（longest-match-first）。

從 glossary B 表解析（中文, EN）詞對；對 docs-zh 全譯文：
1. 剝除程式碼塊/行內 code/blockquote/HTML 註釋等非正文區
2. 依中文長度遞減，先移除「中文（…）」已括注形式（容許括注前空白或至多一個換行含 CRLF）
3. 剩餘裸中譯 = finding（B 類每次出現皆須括注）

**碰撞詞 skip**：B 類詞的中譯若與日常中文/其他詞類同形（配置、回測、證明…），
每次括注不可機械強制——列於 SKIP_ZH，僅人工把關（glossary 各條目附註語境）。

用法：python3 ai-analysis/scripts/term_gate.py
"""

import pathlib
import re
import sys

AI_DIR = pathlib.Path(__file__).resolve().parent.parent
GLOSSARY = AI_DIR / "glossary.md"
DOCS_ZH = AI_DIR / "docs-zh"

B_SECTION = re.compile(r"^## B\. 中譯＋每次括注(.*?)(?=^## )", re.MULTILINE | re.DOTALL)
ROW = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|", re.MULTILINE)  # 不錨尾：容忍未來加第三欄（取前兩欄）

# 中譯與日常中文/其他詞類碰撞的 B 詞——機械 gate 跳過，人工把關
SKIP_ZH = {
    "配置",  # allocation vs config（C）
    "回測",  # backtesting vs backtest（C 回測）
    "證明", "確認", "拒絕", "駁回", "參考", "產物", "摘要",  # 日常動/名詞同形
    "介面",  # surface vs interface 泛指
    "權限",  # entitlement vs permission
    "清理",  # teardown vs generic 清理
    "入口", "出口",  # ingress/egress vs 群入口等泛指
    "即時",  # eager vs real-time（live）
    "主題",  # topic vs generic
    "世代",  # epoch vs generation
    "停損", "停利",  # 微結構慣用語已自然化（停損單等複合仍嚴格）
    "持久",  # durable（與 C 類「持久化」同形）
    "幀", "定界",  # frame/framing（已高頻自然化）
    "清除",  # purge（cache）與 trigger 清除同形
    "基準",  # benchmark（比較基準）與效能基準（performance benchmark）同形
    "交叉", "階梯",  # crossed/ladder（book 語境）與日常中文同形
}

# 已註冊複合詞/自然化複合（strip 用，不產 finding）
# 「強化學習」（C：reinforcement learning）含 B 詞「強化」子字串——複合詞先行剝除，不影響其餘語境對「強化」的強制括注
STRIP_WORDS = ("成交量", "成交價", "委託管理系統", "委託清單", "客戶端委託", "未成交委託", "未成交", "已成交", "強化學習")


def parse_b_pairs() -> list[tuple[str, str]]:
    section = B_SECTION.search(GLOSSARY.read_text(encoding="utf-8"))
    if not section:
        return []
    pairs = []
    for row in ROW.finditer(section.group(1)):
        en_cell, zh_cell = row.group(1), row.group(2)
        if en_cell.startswith(("-", "EN", ":-")) or "未登錄" in zh_cell:
            continue
        for zh_part in re.split(r"[／/、]", zh_cell):
            m = re.match(r"([^（]+)（[^）]*）", zh_part.strip())
            zh = m.group(1).strip() if m else ""
            if zh and zh not in SKIP_ZH:
                pairs.append((zh, en_cell.strip()))
    return pairs


def strip_non_prose(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = re.sub(r"`[^`\n]*`", "", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)  # HTML 註釋非讀者可見正文（含跨行），豁免
    text = re.sub(r"^> .*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^#.*$", "", text, flags=re.MULTILINE)  # 標題行用複合形式（如「委託成交事件」），豁免
    return text


def strip_annotated(text: str, pairs: list[tuple[str, str]]) -> str:
    for zh, _en in pairs:
        # B 詞與 `（` 間容至多一個換行＋前後空白/定位/CR（單一硬換行與 CRLF 豁免，多空行不豁免）；
        # 其他字元（如句號）不匹配，避免誤吞「成交。其他（…」類正文
        text = re.sub(re.escape(zh) + r"[\t \r]*\n?[\t \r]*（[^）]*）", "\x00", text)
    for w in STRIP_WORDS:
        text = re.sub(re.escape(w), "\x00", text)
    return text


def main() -> int:
    pairs = sorted(set(parse_b_pairs()), key=lambda p: -len(p[0]))
    if not pairs:
        print("[FAIL] glossary B 表解析出 0 詞對——檢查表格式")
        return 2
    findings = []
    for f in sorted(DOCS_ZH.rglob("*.md")):
        text = strip_annotated(strip_non_prose(f.read_text(encoding="utf-8")), pairs)
        for zh, en in pairs:
            for m in re.finditer(re.escape(zh), text):
                start = max(0, m.start() - 12)
                ctx = text[start : m.end() + 12].replace("\x00", "…").replace("\n", " ")
                findings.append(f"{f.relative_to(DOCS_ZH)}: 「{zh}」（{en}）…{ctx}…")
    if findings:
        print(f"[FAIL] {len(findings)} bare B-term occurrence(s):")
        for line in findings:
            print(f"  {line}")
        return 1
    print(f"[OK] term_gate: {len(pairs)} strict B-pairs, 0 bare occurrences")
    return 0


if __name__ == "__main__":
    sys.exit(main())
