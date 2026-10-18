# consistency 六維單檔檢查：concepts/events/order_denied.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_denied.md` | **評分**: 96/100

檢查基準：全文完整讀取（46 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_denied.md`（35 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+11/−8，與 receipt 宣稱一致）逐 hunk 核對；W1 events-A 批 receipt（`receipts/w1-events-a.md`）order_denied 列（B=2/C=2）與 C 類重譯要點逐項獨立複核（未抄 receipt 結論）；欄位表 1 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 execution/index.md（本地拒絕總表／order-denied-reasons 錨點）取證；跨頁對照 events/index.md 轉移表（:59）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `9d5099b7775d32d2acf4022ef54666cdb38910bc`：`git hash-object docs/concepts/events/order_denied.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，2 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**0 單格溢出**。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中；舊主語「`ExecutionEngine` 會將它套用」0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 11 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 正文 C：主語 `ExecutionEngine`→執行管線（execution pipeline）；「無法提交一筆原本有效的委託」語義 | PASS | ZH 13 行「記錄 Nautilus 系統無法提交一筆原本有效的委託（order），例如因為風控限額或不支援的功能。**執行管線**會將它套用」＝EN "records that the Nautilus system cannot submit an otherwise valid order…The **execution pipeline** applies it"；舊主語殘留掃描 0 命中 |
| 2 | 四類否決主體段（B 新增） | PASS | ZH 15 行「風控引擎（risk engine）、執行引擎（execution engine）、執行演算法（execution algorithm）與執行客戶端都可以拒絕（deny）委託（order）。」＝EN "The risk engine, execution engine, execution algorithms, and execution clients can all deny an order." 四主體逐一對應 |
| 3 | reason 欄位 C：自由描述→「標準化原因碼＋選用診斷後綴」契約語義 | PASS | ZH 25 行「標準化的拒絕（denied）原因碼，可附選用的診斷後綴。」＝EN "The standardized denied reason code, with an optional diagnostic suffix." |
| 4 | 相關指南改寫＋新連結（B）：Execution 描述改「交易前管線」；denied 原因另立一條 | PASS | ZH 39 行「Execution — 風控檢查與交易前管線」＝EN "Risk checks and the pre-trade pipeline"；40 行獨立連結帶 `#order-denied-reasons` 錨點＋「標準化的代碼集與訊息形式」描述——兩條未互相吞併 |

**跨頁取證**：events/index.md:59 轉移表列 `Initialized -> Denied`＋`on_order_denied`——與本頁 17 行互證一致；譯註 2 宣稱的 execution 頁對照：`concepts/execution/index.md` 本地拒絕（denial）總表與「委託（order）拒絕（denied）原因」節實存（corpus link_check 錨點全綠）。

### 1. 自洽性 ✅

- 「拒絕（denied）」＝本地否決語境貫穿導讀（9）、正文（13、15）、欄位（25）、譯註（45）；與「駁回（rejected）」（venue 端）分工頁內兩次明示（導讀、譯註 1），無混用。
- 導讀「委託（order）生命週期最早的否決節點（`INITIALIZED` -> `DENIED`）」與正文典型轉移一致。

### 2. 矛盾性 ✅

- 頁內無矛盾；「委託（order）從未送達 venue」（譯註 1）與正文「無法提交」同向；與 order_rejected.md「提交已進入執行」（:8）成對比分工，兩頁敘述互補不衝突。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；四類否決主體段位置＝EN（定義句之後、典型轉移之前）；相關指南 4 條 1:1（版序含新連結居第三＝EN 版序）。

### 4. 自包含 ✅

- 11 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 2 條——`events/index.md#common-python-order-event-fields`（21 行）、`execution/index.md#order-denied-reasons`（40 行）——錨點存在於 EN 目標頁標題集；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 1/1 列與 EN 對應（`reason`｜`str`｜必填）；四主體列舉順序＝EN（risk engine→execution engine→execution algorithms→execution clients）。
- 「otherwise valid（原本有效）」「for example（例如）」語氣限定零弱化。

### 6. Signal/Noise ✅

- High Signal：本地否決語義（從未送達 venue）、四類否決主體、reason 契約（標準化原因碼＋診斷後綴）、與 rejected 的雙路徑分工。
- Low Noise：譯註 2 條皆有跨頁取證；無重複解釋。

### 問題清單

無 🔴／🟡／🟢——六維全過、機械檢查全零、譯註宣稱全真。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；表格零溢出；殘留掃描全零（含舊主語殘留）；corpus 雙 gate 全綠（本頁 0 findings）。R5 四項全 PASS——主語變更、四主體段、reason 契約語義、雙連結分工全部落地。可過 gate（C 類重譯密度最高頁之一，落地乾淨）。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
