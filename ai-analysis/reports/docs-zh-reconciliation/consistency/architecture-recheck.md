# consistency 六維單檔重查（recheck）：concepts/architecture.md

- **評分：9.4 / 10 — Gate PASS（0 🔴 / 0 🟡 / 3 🟢，三個 🟢 全為首查沿襲項，非本次變更引入）**
- ZH 頁：`ai-analysis/docs-zh/concepts/architecture.md`（現行 736 行，全文完整讀取）
- EN 對照：`docs/concepts/architecture.md`（754 行）
- 吸收頁：`ai-analysis/docs-zh/developer_guide/design_principles.md`（148 行，未提交版）＋其 receipt `receipts/dg-design-principles.md`

## 檢查基準

本報告為 **recheck**（非全量首查）：首查報告 `consistency/architecture.md`（9.2/10，1 🟡）已完成六維全量檢查並 commit。其後兩筆未提交跟進變更（`git diff HEAD` 共 3 處）：①導讀一句「既有譯文暫存於頁尾待分流」→「既有譯文已併入該頁對應節」；②譯註 rc7 條同步改為「譯文已隨該頁重對齊併入，原待分流小節刪除」；③刪除整個頁尾「## 待分流」小節（111 行）。本次以 six-dim whole-document 視角驗證刪除與改寫後全頁仍自洽，並交叉驗證吸收完整性。未變更內容（正文 736 行中的絕大部分）沿用首查結論，僅對受 delta 影響面（殘留／連結／結構／mermaid）重新機械覆核。

- 對齊基準：`55c0e82053`（v2.0.0rc7）／EN architecture blob `e0236d15a37f248a773c6c2d5cb2c93e0a919ab2`／EN design_principles blob `d22480726a234c206fd23ee26e70187eaa226ee5`——兩檔 `git hash-object` 實測與頁首宣稱一致，且 `git diff 55c0e82053 HEAD` 對兩 EN 檔皆空（新鮮，證據 3）。
- 檢查日期：2026-10-18。

## 各維結果

### 1. 自洽性（10/10）

- **導讀新句（L9）事實正確**：「既有譯文已併入該頁對應節」屬實——被刪三節在 design_principles.md 對應節全數在場：品質屬性→「## 設計優先序」(L16)、資料完整性與快速失敗政策→「## 資料完整性（data integrity）與失敗」(L29)、保證驅動工程→「## 可執行的不變量（executable invariants）」(L68)；三節亦即該頁導讀所稱「前三節自架構頁移入」的前三個 H2，兩頁敘述互證一致。
- **譯註新句（L726）事實正確**：「譯文已隨該頁重對齊併入，原待分流小節刪除」——小節刪除即本次 diff 本身；design_principles 已重對齊 `55c0e82053`（檔頭宣稱＋blob 實測＋receipt 記錄）。
- **三方口徑一致**：architecture 導讀 L9 ↔ architecture 譯註 L726 ↔ design_principles 譯註 2（L146「譯文自該頁頁尾待分流小節吸收重對齊……該小節隨之刪除」），對搬移方向、重對齊事實、小節刪除三件事敘述一致，無「暫存中」與「已併入」的殘留矛盾。
- **首查 🟡-1（Failure closure 誤名）隨小節刪除而解消**：誤名文字存在於被刪的待分流子 banner（舊 L780），現行全檔 0 命中；吸收頁正確命名「失敗圍堵（failure containment）」(L62)。

### 2. 矛盾性（10/10）

未發現矛盾。刪除待分流後，原與其共存的 panic/abort 三處口徑（L495/L518 正文）不受影響；正文 L517 指向 design_principles `#data-integrity-and-failure` 的互補連結語義（「由無法復原的不變量違規引發的 panic，會立即終止行程」）與吸收頁 L60「無法恢復的不變量（invariant）違規，會在無效狀態傳播之前終止操作或行程」語義連續，無斷層。

### 3. 順序（10/10）

- H2 序列機械抽取：`導讀 → 正文 → 架構風格 → 系統架構 → 崩潰即恢復設計 → 框架組織 → 程式碼結構 → 譯註 → 相關指南`——正文五個 H2 與 EN（Architectural style → System architecture → Crash-only design → Framework organization → Code structure → Related guides）逐一同序，corpus scaffolding（頂部導讀/正文、尾部譯註→相關指南）完整無跳級；全檔標題層級 0 跳級（證據 6）。
- 待分流原為尾部最後一節，刪除後譯註→相關指南收尾，無懸空結構。

### 4. 自包含（10/10）

- 頁內 43 個連結（36 唯一）全解析：36 FILE-OK／ANCHOR-OK、0 MISSING（證據 5）；corpus 級 `link_check.py` gate 1821 links all resolve、exit 0（證據 8）。
- 原指向待分流小節的頁內引用：corpus 掃描 `architecture.md#` 全部 12 處入鏈所用錨點（`#environment-contexts`/`#crash-only-design`/`#data-flow-life-of-a-quote-tick`/`#memory-allocation`/`#common-core`）皆存在於現行 EN，無任何 `#待分流`（含 URL-encoded 形式）引用（證據 7）。
- 對 design_principles.md 的 5 處跨頁連結（導讀 L9、正文 L13/L30、L517 帶錨點、譯註 L726、相關指南 L730——共 6 處）目標存在；`#data-integrity-and-failure` 對到 EN H2（ref 版 L25）。

### 5. 精準（9/10）

- **mermaid 7 圖 byte-identical 複驗**：逐圖抽出 diff，7/7 IDENTICAL（含系統架構 flowchart 1063B、quote tick sequenceDiagram、order sequenceDiagram、Component stateDiagram-v2、Actor/Component classDiagram、相依流向、Rust crate 依賴圖）——本次變更未觸及（證據 4）。
- **吸收忠實度（重對齊非逐字搬）**：對 `git show 55c0e82053:docs/developer_guide/design_principles.md` 抽 3 個語義點對照（詳下節），並以 6 個標記字串機械對照（證據 9）：舊待分流獨有句（Rust 所有權句、differential fuzzing 句、舊首句「架構決策往往是在多個優先事項之間取捨」）在吸收頁 0 命中；新 EN 對應句（「透過型別與明確的失敗合約」「設計決策會大致依下列順序衡量」「預期中的網路、儲存」）各 1 命中——符合 receipt「搬移時重譯，不可逐字照搬」裁定。
- 扣分沿襲：🟢-1/🟢-2/🟢-3（見問題清單），均非本次引入。

### 6. S-N（10/10）

- 845 → 736 行：刪除的 111 行全部是被取代的暫存譯文（過期備份），屬淨訊號削減；導讀/譯註各保留一句歷史指涉（必要的事實記錄），無重複無空話。與 EN 754 行的差額回歸正常 scaffolding 量級。
- corpus 殘留 `待分流` 僅餘：本頁 L726 與 design_principles L146（歷史記錄文字）、data/index.md（catalog 拆分案，另有工單）、execution/index.md L546 與 policies.md L214（同型「已併入後刪除」歷史記錄先例）——無活躍暫存區誤導。

## 吸收完整性交叉驗證（工作單重點 2、3）

逐節比對被刪內容清單 vs design_principles 對應節：

| 被刪待分流節 | 吸收頁對應節 | 內容比對結論 |
|---|---|---|
| 品質屬性（quality attributes） | 設計優先序 (L16-27) | 首句依新 EN 重譯；六項清單逐字復用；新 EN 增補的末段（效能改善/可測性/上線）已新譯。EN 保留內容零遺漏 |
| 保證驅動工程（assurance-driven engineering） | 可執行的不變量（executable invariants） (L68-79) | 首段/bullet 1/4/尾段/延伸閱讀復用；bullet 2 依新 EN 簡化 fuzzer 表述；bullet 3 重譯（舊 Rust 所有权句隨 EN 移除）。EN 保留內容零遺漏 |
| 資料完整性與快速失敗政策（含 3 個 H4＋金句 blockquote＋rust 範例） | 資料完整性（data integrity）與失敗 (L29-66) | 首段＋金句 blockquote 復用（EN 逐字）；快速失敗原則首句＋三組清單（4+4+4）逐字復用；「適用時機」panic/`Result` 清單→新 EN 概括段重譯（L60）；H3 失敗圍堵全新譯。**未搬三項**（rust 範例 block、末兩段核心型別/panic=abort、crash-only 附註）經 `git show 55c0e82053` 機驗均為 EN 已刪內容（ref 版 L31-73 無任何 code block 與該等段落），屬宣告過的刻意不搬（receipt 處置表），非遺漏；crash-only 第 6 條語義由 L60「無法恢復的不變量違規，會在無效狀態傳播之前終止操作或行程」承接 |

3 個語義點對照 EN（ref `55c0e82053`）：

1. **Design priorities 首句**：EN "Design decisions weigh these quality attributes in roughly this order" ↔ ZH L18「設計決策會大致依下列順序衡量這些品質屬性」——忠於新 EN 的「依序衡量」框架；舊譯「多個優先事項之間取捨」的 trade-offs 框架（對應舊 EN）未照搬。
2. **Executable invariants bullet 3**：EN "Enforce ownership and state invariants through types and explicit failure contracts. Add formal tools where their assurance benefit justifies their cost." ↔ ZH L74「透過型別與明確的失敗合約，落實所有權（ownership）與狀態不變量（invariant）；只在保證效益足以抵銷成本時，才引入形式化工具」——舊譯的 Rust 型別系統/`Result`/panic-abort 細節隨 EN 移除正確消失。
3. **Data integrity 概括段**：EN "Expected network, storage, business-validation, and user-input failures have explicit error surfaces. Unrecoverable invariant violations stop the operation or process before invalid state propagates." ↔ ZH L60「預期中的網路、儲存、業務驗證與使用者輸入失敗，都有明確的錯誤介面（error surface）。無法恢復的不變量（invariant）違規，會在無效狀態傳播之前終止操作或行程」——四類失敗枚舉、error surface、終止時點語義逐項對應，rust.md 錨點保留。

**結論：三節全併、EN 保留內容零遺漏；未搬內容全數對應 EN 已刪物，屬 receipt 裁定的刻意處置。**

## 問題清單

| 級別 | 維度 | 行號 | 描述 |
|---|---|---|---|
| 🟢 | 精準 | L9 | 導讀「品質屬性（quality attribute）」括注用單數，與歷史節名及吸收頁用法「品質屬性（quality attributes）」複數不一致（首查前即存在，非本次引入；可順手下改成複數） |
| 🟢 | 精準 | L9 | 導讀 L0-L7 分層列舉非窮盡：未列 L3 `execution`（`ExecutionEngine`）與 L4 `portfolio`（`Portfolio`）——首查 🟢-1 沿襲，非本次引入 |
| 🟢 | 精準 | L554 | 「### 基礎設施與執行環境」將 runtime 自然化——首查 🟢-2 沿襲（glossary runtime 條採保留），可辯護，非本次引入 |

## 機械驗證證據

| # | 命令 | 結果 |
|---|---|---|
| 1 | `rg -n '待分流｜Design priorities｜Executable invariants｜Data integrity and failure｜品質屬性（quality attribute｜保證驅動工程' ai-analysis/docs-zh/concepts/architecture.md` | 2 hit（L9 導讀、L726 譯註，皆歷史指涉）；EN 節名三詞 0 hit；exit 0 |
| 2 | `rg -n 'data-integrity-and-fail-fast-policy' ai-analysis/` | docs-zh/ 0 hit（僅 reports/ 歷史報告 4 hit，記錄修復事實） |
| 3 | `git hash-object docs/concepts/architecture.md docs/developer_guide/design_principles.md` ＋ `git diff --stat 55c0e82053 HEAD -- <兩檔>` | blob=`e0236d15a37…`／`d22480726a23…`（=兩頁檔頭宣稱）；diff 空（EN 新鮮） |
| 4 | mermaid 抽出逐圖 diff（`uv run --project python --no-sync python .agent-tmp/docs-zh-consistency/architecture-recheck.py`） | zh=7 en=7，7/7 IDENTICAL（1063/482/672/1065/969/226/875 B） |
| 5 | 同腳本連結解析 | 43 links／36 unique，0 MISSING-FILE／0 MISSING-ANCHOR |
| 6 | 同腳本標題檢查 | HEADING-JUMPS 0；H2 序列九節完整（見順序維） |
| 7 | `rg -n 'architecture\.md#｜%5B｜%E5%BE%85' ai-analysis/docs-zh/ -g '*.md'` | 入鏈錨點全存在於現行 EN；`#待分流`（含 URL-encoded）0 命中 |
| 8 | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | `[OK] link_check: 1821 link(s) all resolve`，exit 0 |
| 9 | 標記字串 `rg -cF`×6（舊 HEAD 待分流 vs 吸收頁） | 舊句（Rust 所有权句／differential fuzzing／舊首句）在吸收頁 0 命中；新句三條各 1 命中——重對齊非逐字搬 |
| 10 | `git show 55c0e82053:docs/developer_guide/design_principles.md`（L1-94 全讀） | 三吸收節 EN 原文在場；無 rust code block、無 panic/`Result` 清單、無 panic=abort 段——未搬三項均為 EN 已刪 |

## READ-ONLY 聲明

本工單僅寫入本報告 `ai-analysis/reports/docs-zh-reconciliation/consistency/architecture-recheck.md` 與 `.agent-tmp/` 暫存輸出；未修改任何 docs-zh 頁面、glossary、README 或其他檔案。
