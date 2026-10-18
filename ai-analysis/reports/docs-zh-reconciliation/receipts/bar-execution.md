# Receipt：bar-execution.md 對帳（W2b 尾段）

- 頁面：`ai-analysis/docs-zh/concepts/backtesting/bar-execution.md`
- EN：`docs/concepts/backtesting/bar-execution.md`（ref `55c0e82053`，blob `720795986276950233f06adc17184521de8add54`）
- 前次對齊：`77ca77bd8d`；本次 drift diff＝10 hunks
- 完成日：2026-10-17

## 逐節分類→處置表

| # | hunk（EN diff） | 節 | 變更摘要 | 分類 | 處置 |
|---|---|---|---|---|---|
| 1 | `@@ -1,8` | 開頭段落 | therefore→thus＋rewrap | A | EN 引用塊同步 thus；譯文「因此」不變 |
| 2 | `@@ -11,7` | 時間戳慣例 warning | 強調範圍 `**close**`→`**close of the interval**` | A | 譯文粗體改為「**區間的收盤**」 |
| 3 | `@@ -20,11` | adapter 段 | Where→If＋custom data 拆獨立段 | A | 拆段＋「當」→「若」 |
| 4 | `@@ -34,8` | Processing bar data | `, but they`→`. These bars` 句構 | A | 句構同步「。這些 bar 不會…」 |
| 5 | `@@ -45,8` | resting orders 段 | therefore→thus＋句子併接 | A | 譯文語義已等價，未動 |
| 6 | `@@ -56,24` | OHLC 模擬 | every→each、`**deterministic heuristic**` 加粗、path-matters 句序重排 | A | EN 引用塊＋譯文加粗；句序改為「先被造訪的價位決定…；因此，當…」 |
| 7 | `@@ -86,6` | OHLC code sample | ＋`decimal.Decimal`、`MakerTakerFeeModel`、`fee_model` | B | 逐字同步（機械 diff 驗證 identical） |
| 8 | `@@ -94,12` | 提交時機 latency 段 | 兩種釋出路徑整段改寫 | **C** | 全段重譯（見要點 C1） |
| 9 | `@@ -108,14` | 提交時機 code sample＋note 塊 | ＋`fee_model`；`:::note`→`:::warning[標題]`＋句構重寫 | B＋**C** | code 逐字；warning 塊重譯（見要點 C2） |
| 10 | `@@ -137,4` | 內部聚合尾段 | `only` 加粗 | A | 譯文粗體同步 |

統計：10 hunks＝A×7、B×2（皆 code sample 純新增行）、C×2（節級就高：提交時機節整節按 C 檢視）。

## C 類重譯要點

### C1 提交時機 latency 段（hunk 8）

1. 分類框架全新：舊譯「於下一個資料時間戳抵達的委託，會在下一根 bar 的 OHLC 掃過之後才結算」已被
   「first bar at or after arrival」（抵達時間戳**當時或之後**的第一根 bar）取代——hunk 貼補會把結算
   時點錯植到「下一根」。
2. 兩個 bullet 的對比是規則核心：bullet 一僅釋出**該 instrument** 的命令；bullet 二「不受限結算」釋出
   「**所有**當時到期的命令」——漏譯「所有」即反轉語義。語彙全部對齊 execution-flow 成稿：在途（inflight）
   佇列＝latency queue、釋出（release）、結算點（settlement point）、資金費率（funding rate）結算、關閉排空。
3. 末段兩個否定句缺一不可：另一 instrument 的市場資料不釋出（過時的 book 狀態）、portfolio 快照計時器
   （每日權益曲線＋`PortfolioConfig.snapshot_interval_ms` 取樣）不釋出較舊遞延命令——與 execution-flow
   「命令結算」表完全同構，可交叉驗證。

### C2 note→warning 塊（hunk 9 後半）

1. admonition 升級 `:::note`→`:::warning[Next-bar-open fills and look-ahead]`，標題須中譯（corpus 慣例
   `:::warning[中文]`，如 execution/policies.md 先例）：「以下一根開盤價成交（fill）與前視（look-ahead）」。
2. 語氣變化：「would introduce look-ahead」（假設）→「it introduces look-ahead」（直述判斷）——譯文從
   條件式改為「就會引入」直述。
3. 因果鏈三子句順序不可調換（上一根 bar 形成訊號安全 → 下一根開盤在派發前先被處理 → 用當前 bar 開盤
   ＝前視），EN 以 But/If 明示轉折，譯文以「；但／若」對應。

## 新術語待辦（禁自改 glossary，僅登記）

- **不受限結算（unrestricted settlement）**：本頁首現括注。建議 glossary 收錄——回測命令結算時序語境，
  與「結算點（settlement point）」（glossary 已收）同族。
- 附帶觀察：「經交易所路由（exchange-routed）」為描述性譯法（execution-flow 無此詞形）；後續頁面若
  出現同詞需統一譯法。

## 待分流清單

無（EN 無內容移往他頁；本頁頁尾亦無既有「待分流」節）。

## 未涵蓋變更

零聲明：`git diff 77ca77bd8d..55c0e82053 -- docs/concepts/backtesting/bar-execution.md` 全部 10 hunks
皆已處置（見上表）；EN 定稿全文已通讀複核。

## 頁內附帶修正（非 diff 內、目標頁品質項）

4 處重複括注 artifact 清除（皆落在本次編輯節內）：`撮合引擎（matching engine）（matching engine）`×1、
`委託（order）（order）`×2、`回呼（callback）（callback）`×1。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → exit 0：`[OK] link_check: 1835 link(s) all resolve`
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → 首輪 exit 1（本頁 2 處裸用「釋出」——C 類重譯段動詞逐次括注遺漏）；補注後 exit 0：
  `[OK] term_gate: 319 strict B-pairs, 0 bare occurrences`
- code sample 機械複驗：awk 抽取 ZH/EN 兩檔全部 python block 逐字 `diff` → `CODE BLOCKS IDENTICAL`
- 未跑 `--drift --en-ref`（dirty tree fail-closed，依模板 🔴 約束；commit 後由主 session 統一驗）

## 併行變更聲明

工作期間 `ai-analysis/docs-zh/concepts/backtesting/fill-models.md` 被其他 worker 修改（非本工單所動；
本工單僅編輯目標頁與本 receipt）。上述 gate 全綠計數（1835 links／319 B-pairs）已含該檔 in-flight 狀態，
無需歸因拆分。

## 模板反饋

- term_gate 的 B 詞**逐次括注**規則涵蓋動詞（如 release 於重譯段出現 6 次、每處都要括注）——C 類段落
  動詞密集時首輪易漏（本次被抓 2 處）。建議模板 C 類重譯要點加一條提醒：「B 詞逐次括注含動詞
  （release/drain/settle 等）」。
- 其餘無反饋；流程與欄位可行。
