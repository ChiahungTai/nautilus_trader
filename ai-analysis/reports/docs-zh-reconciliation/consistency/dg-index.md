# consistency 六維單檔檢查：developer_guide/index.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/developer_guide/index.md` | **評分**: 97/100

檢查基準：全文完整讀取（ZH 46 行、EN 35 行，非 diff）；對照 EN 原文 `docs/developer_guide/index.md`（working tree 與 `55c0e82053` hash 相等＝零 drift）；無 code fence（兩側 0）；ZH 4 標題＝EN 2 內容標題＋導讀／正文模板層；1 條 EN echo blockquote 以 whitespace-normalized 子串比對（verbatim）；receipt `w1-dg-howto.md` dg/index 列（A=1/B=3）獨立複核；21 條目錄連結逐條對照 EN 與 21 個目標 ZH 頁 H1；「回呼」裸詞中間態掃描。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `bda18139474a665fa564629b848dd6f510e5f967`：`git hash-object docs/developer_guide/index.md` 實算完全一致；EN 檔 `git status --porcelain` 零輸出——零 drift，freshness 宣稱準確。
- 「回呼」中間態掃描（receipt §驗證證據指定項）：`rg '回呼'` 本頁 1 命中＝28 行 glossary 註冊全形「回呼（callback）」內，無裸詞。
- corpus gate：link_check 1986 全解析（exit=0）；term_gate 336 pairs 0 bare（exit=0）。

### R5 獨立對照（receipt dg/index 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | "uses…architecture"→"has"（採用→具有） | PASS | EN 5 "NautilusTrader **has** a Rust core with Python bindings"；ZH 14「NautilusTrader**具有**…」——has 語態落地 |
| B | 新增 3 連結（callback dispatch／runtime conformance／Python adapters） | PASS | ZH 28／29／41 三條在，詞形分別＝glossary B:362 註冊形「回呼（callback）派發合約（callback dispatch contract）」、目標頁自身 H1「runtime 符合規範（conformance）合約（Runtime Conformance Contract）」、目標頁自身 H1「Python adapter 介面（Python Adapter Interface）」 |
| B | 導讀 18→21 計數＋設計原則列舉 | PASS | ZH 8「列出全部 **21** 個子頁連結——從環境設定、**設計原則**、編碼標準、測試、效能基準到 FFI 與插件」；機械點數目錄 21 條＝EN 21 條且逐一同序（environment_setup→plugins） |

### 1. 自洽性 ✅

- 三行架構 bullets（Rust 負責效能關鍵／Python 面向使用者 API／PyO3 搭橋）與導讀「Rust 核心＋Python 繫結（binding）」總述同構；「繫結（binding）」用形＝glossary B 表註冊形（ffi↔dg/rust receipt 語彙對照節確認的先例）。
- 目錄 21 條連結詞形除 3 新連結外均沿既有各頁 H1 或短形（Shell／Rust／Python／Adapters＝專有名詞短形，EN 同款短形）。

### 2. 矛盾性 ✅

- 「委託（order）撮合」（16）＝EN "order matching"，與 corpus「撮合引擎（matching engine）」家族同源不矛盾。
- 導讀「最後一階是…」「由此進入」定位與正文「開發與擴展…或回饋貢獻」（12＝EN 3）互補，無重複敘事衝突。

### 3. 順序 ✅

- EN 2 個內容標題（# Developer Guide／## Contents）→ ZH 同序（# 開發者指南（Developer Guide）／## 目錄（Contents）），加導讀（6）／正文（10）兩模板層；無譯註節（本頁為純導覽頁，sibling getting-started 類導覽頁同款極簡結構，無自洽問題）。
- 21 條目錄與 EN Contents 21 條**逐一同序**（機械點數：environment_setup、design_principles、callback_dispatch、runtime_conformance、coding_standards、shell、rust、python、testing、test_datasets、docs、markdown_style、releases、security、adapters、python_adapters、spec_data_testing、spec_exec_testing、benchmarking、ffi、plugins）。

### 4. 自包含 ✅

- 21 條連結全為 `../../../docs/developer_guide/<page>.md` 相對路徑，逐一 ls 實存；corpus link gate 1986 全解析覆蓋。
- 檔頭 `../../glossary.md`／`../../README.md` 解析正確（`docs-zh/` 上兩層）。
- 讀者無需外部資訊：雙語架構三 bullets 自含說明。

### 5. 精準度 ✅

- 21 條連結路徑與 EN 15-35 逐條 1:1（無多無漏無錯序）；blob 宣稱實算一致（第 0 節）。
- EN echo ×1（20 "This approach combines Python's simplicity and ecosystem with Rust's performance and memory safety."）verbatim MATCH；ZH 22 譯文「簡潔與生態系／效能與記憶體安全」四要素齊。
- 三 bullets（16-18↔EN 7-9）：networking→網路、data parsing→資料解析、order matching→委託（order）撮合、performance-critical→效能關鍵；strategy development→策略開發、configuration→配置、system integration→系統整合；minimal overhead→最小的開銷——逐要素對位。

### 6. Signal/Noise ✅

- High Signal：導讀把本頁定位為進入點並預告 21 頁族譜（環境→原則→標準→測試→基準→FFI/插件），與正文三行架構分工——均為讀者導航價值，無稀釋。
- Low Noise：純導覽頁無 fence、無贅餘段落；EN echo ×1 為 corpus 慣例。
- 引用語法 23 條全部 `[描述](path)` 形。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（跨頁字面） | 8、30 | 連結詞形「編碼標準（Coding Standards）」（導讀列舉＋目錄連結）與目標頁 `coding_standards.md` H1「編碼規範（Coding Standards）」字面分歧；EN 側連結文字＝目標頁 H1（皆 "Coding Standards"）故此分歧為 ZH 編譯層產物。「編碼規範」在目標頁（H1＋導讀＋正文）與 dg-testing 等鄰頁貫穿用「規範」，建議統一為「編碼規範」；term_gate 兩形皆非 B 詞故不攔。 |

### 改善建議

1. （🟢 可選）28-30 行一帶連結文字與導讀列舉改「編碼規範（Coding Standards）」以對齊目標頁 H1——一行編輯，建議隨下批 fix 收斂。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢（跨頁連結詞形與目標 H1 分歧，一行可修）。R5 三項獨立對照全 PASS（has 語態、3 新連結詞形逐一取證、21:21 同序點數）。機械基礎：EN blob 宣稱實算一致且零 drift、21 條連結路徑逐條對 EN、echo verbatim、裸「回呼」零命中、link_check 1986 全解析、term_gate 336 pairs 0 bare。可過 gate。

### 機械驗證證據表

| # | 項目 | 命令 | 結果 | exit |
| --- | --- | --- | --- | --- |
| 1 | EN blob 宣稱 | `git hash-object docs/developer_guide/index.md` | `bda18139474a…`＝宣稱 | 0 |
| 2 | EN 零 drift | `git status --porcelain docs/developer_guide/index.md` | 空輸出 | 0 |
| 3 | 標題／目錄序列 | pagecheck 枚舉＋逐條點數 | 2:2 同序；目錄 21:21 同序同路徑 | 0 |
| 4 | EN echo blockquote | whitespace-normalized 子串比對 | 1/1 MATCH | 0 |
| 5 | 裸「回呼」掃描 | `rg '回呼' <本檔>` | 1 命中＝B:362 註冊全形內 | 0 |
| 6 | corpus 連結 | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | `[OK] 1986 link(s) all resolve` | 0 |
| 7 | corpus 術語 | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | `[OK] 336 strict B-pairs, 0 bare occurrences` | 0 |
| 8 | 目標頁 H1 對照 | `rg -m1 '^# '` 21 個 dg ZH 頁 | 21/21 讀取比對（分歧僅編碼標準一項，見 🟢） | 0 |

---

*READ-ONLY 聲明：本報告僅寫入 `ai-analysis/reports/docs-zh-reconciliation/consistency/dg-index.md` 一檔；未修改任何頁面、glossary、README、receipt 或其他檔案。暫存輸出位於 `.agent-tmp/final-cons/`。*
