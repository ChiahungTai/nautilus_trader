# Receipt：concepts/python.md（W2 新頁全譯）

> 工單：docs-zh 新頁翻譯——concepts/python · 2026-10-18 · 流程照 per-page-workorder.md 步驟 2-5（新頁，跳過步驟 1 diff 分類）
> 基準：EN 全譯 @`55c0e82053`（工作樹 EN 與 ref 零 diff 已證：`git diff --stat 55c0e82053 -- docs/concepts/python.md` 空輸出）；EN blob `b80dfebf74ca15c1dccc624cbda90a31e2f4361e`
> 譯文：`ai-analysis/docs-zh/concepts/python.md`（新建）
> 語彙對照：與 `developer_guide/python.md` 成稿核對（頁域區分見其導讀——開發指南 vs 本概念頁）；託管／宿主（host）／協調式關閉／熱重載沿 live.md 成稿；門面（facade）／繫結（binding）／擴充模組沿 architecture.md；唯讀快取視圖沿 adapters.md 導讀；工具鏈沿 architecture.md:662「執行時不需要 Rust 工具鏈」同句先例。

## 1. 逐節分類→處置表

新頁全譯——EN@55c0e82053 全部 9 個標題（1 個 `#`＋8 個 `##`）逐節對應譯出，無 A/C 分類適用（整頁皆 B 類新增段落翻譯）：

| EN 節（@55c0e82053） | 處置 |
|---|---|
| # Python 導言段（3 句＋Rust/Installation 兩連結） | 全譯；「control surface」首現括注「控制介面（control surface）」 |
| ## Runtime model（含 3 列層職責表） | 全譯；門面（facade）／繫結（binding）／包裝器（wrapper）／所有權（ownership）／訊息匯流排（message bus）逐次括注 |
| ## User components（含 4 列元件表＋2 段） | 全譯；「必須迅速返回」保留同步執行紀律的強制語氣；live-trading 形容詞依 A 類保留 |
| ## Async execution（含 2 列執行模式表＋4 步託管清單） | 全譯；表頭 Execution context／Signal owner 譯執行情境／訊號擁有者；ordered list 起始碼 1.1.1.1. 與 EN 相同 |
| ## Public API contract（含 :::warning admonition） | 全譯；「stub 為 source-derived artifact、.pyi 非獨立定義」因果鏈逐句核對 |
| ## Ownership and lifecycle（3 bullets） | 全譯；dispose() 運行期間＝no-op 非延後請求、del node 先於重新賦值兩處語序從寧核對 |
| ## Support boundaries（2 段） | 全譯；唯讀快取視圖／佇列輸出譯法見 §3 |
| ## Choosing Python or Rust（2 段） | 全譯；能力矩陣為 C 詞不括注 |
| ## Related guides（6 條） | 全譯；EN 頁題保留英文、描述句中譯（rust.md 慣例）；MIGRATION_V2 連結重算為 `../../../MIGRATION_V2.md` |
|（zh 專屬）導讀／譯註 | 新增，corpus 慣例三節；導讀顯式區分 developer_guide/python.md（開發指南）與本頁（概念頁） |

## 2. C 類重譯要點

**不適用**（新頁全譯，無對帳 diff）。本頁最易錯三件事（供 R5 獨立對照）：

1. `run()`/`run_async()` 表的「Signal owner」欄是**訊號處理擁有者**（SIGINT/SIGTERM），Completion 欄兩列差異＝「返回（Returns）」vs「resolve（Resolves）」——future 語義的 resolve 保留英文，不可同譯「返回」。
2. Ownership 節第二 bullet 三個事實不可互換：運行期間節點狀態存取**拋出例外**、`is_running` 與 `handle()` **持續可用**、運行中 `dispose()` 是 **no-op 而非延後請求**（須運行結束後再呼叫）。
3. Public API 合約的判準方向：runtime 屬性**未出現在產生 stub** → 不屬受支援合約（缺席即排除）；`.pyi` 是衍生物非獨立定義——方向反譯即成錯譯。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

| 術語 | 譯名 | 備註 |
|---|---|---|
| coordinated shutdown | 協調式關閉 | live.md:56 既有先例（「掌管事件迴圈與協調式關閉」），本頁表格首次密集使用；建議 glossary 補列 |
| queued output | 佇列輸出 | corpus 首例；queue 家族（佇列壓力（queue pressure）為 B 詞） |
| control surface | 控制介面（control surface） | surface 族 B 詞「介面（surface）」的複合形；developer_guide/rust.md:381「控制介面」為 interface 語境同形，人工把關 |
| compatibility alias | 相容性別名 | :::warning 標題；zh-TW 相容性慣用形 |
| enum member | 列舉成員 | 通用技術名，自然化 |
| read-only cache view | 唯讀快取視圖 | adapters.md 導讀既有先例，非新造 |

## 4. 待分流清單

**無**。新頁全譯，EN 無內容移往他頁。

## 5. 未涵蓋變更＝零聲明

EN@55c0e82053 全部 9 個標題（1 個 `#`＋8 個 `##`）1:1 譯出（paste 對照表已驗；zh 另加導讀／正文／譯註三個 corpus 慣例節，正文為零內容標記節）；表格 3 張逐列核對（pipe 行數 zh=EN=15：層職責表 3 列＋元件表 4 列＋執行模式表 2 列，各含表頭與分隔行）；admonition 1 個（:::warning[Side 列舉相容性別名]）；ordered list 4 項、bullet 3 項與 EN 全等；本頁與 EN 皆無 code block、無數字/幣別/公式（API 名 `OrderSide.NO_ORDER_SIDE`、`PositionSide.NO_POSITION_SIDE`、`dispose_on_completion=False` 逐字核對）；v1 殘留 rg `nautilus_trader\.(model|common)\.` 0 命中（exit 1）。僅動目標頁＋README 一行＋本 receipt。

## 6. 驗證輸出節錄（2026-10-18）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1859 link(s) all resolve`，exit=0。基線 1838（074e4da5c8 commit 記錄）→1859，+21 全來自本工單：新頁 20 條（awk 剝 code fence 往 `](…)` 計數＝20；檔頭 3＋導讀 3＋正文 7＋相關指南 6＋譯註 1）＋README 譯文行 1；無並行頁面干擾。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences`，exit=0（基線 330/0，corpus 全綠含本頁；本頁 0 findings 硬要求達成）。
- 結構核對：heading paste 對照 9:9＋zh 3 慣例節；表格 pipe 行 15=15；無未配對 code fence（link_check 無 WARN 輸出）。
- 錨點存在已驗：EN live.md:117 `## Hosted event loops`、rust.md:22 `### Capability matrix`（本頁兩個錨點連結目標）。
- 硬 gate `--drift --en-ref 55c0e82053` 未跑（工作樹 dirty——fail-closed 為設計行為）；提交後預期 missing 7→6（python 移出 EN 有而 ZH 無清單），由主 session 統一驗。
- 收尾複跑：link_check → `[OK] 1867 link(s) all resolve` exit=0（+8 來自並行新頁 simulation-modules.md，見 §7）；term_gate → exit=1，1 finding **全部位於 `concepts/backtesting/simulation-modules.md`（並行工單進行中頁面，非本頁）**——findings 清單 `grep -c "python.md"`＝0（exit 1），機械歸因本頁 0 findings。本頁 0 findings 硬要求以兩跑共同成立（首跑 corpus 全綠 330/0、複跑 findings 無本頁）。

## 7. 並行變更聲明

開工時 working tree 乾淨（git status 首查空）；本單 gate 首跑時樹上僅有本單產物（README 一行＋新頁），計數 1859/330-0 全綠無需拆分。收尾時新增並行 untracked 檔 `concepts/backtesting/simulation-modules.md`（mtime 晚於本頁 python.md——並行工單進行中，非本單所為）：link_check 1859→1867（+8 全來自該頁）、term_gate 由 0 findings 變 1 finding（抽取器（extractor）裸用，位於該頁元件表）。本單僅動 `ai-analysis/docs-zh/concepts/python.md`（新建）＋`ai-analysis/README.md`（python 行一行）＋本 receipt；gate 計數差異已逐項歸因。
