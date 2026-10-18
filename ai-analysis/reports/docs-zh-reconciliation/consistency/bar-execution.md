# Consistency 六維單檔檢查：concepts/backtesting/bar-execution.md

- ZH 頁：`ai-analysis/docs-zh/concepts/backtesting/bar-execution.md`（全文 178 行完整讀取，非僅 diff）
- EN 對照：`docs/concepts/backtesting/bar-execution.md`（165 行）
- 對齊基準：檔頭 `55c0e82053` · EN blob `720795986276950233f06adc17184521de8add54`（`git hash-object` 實測＝檔頭聲明，**fresh**）
- 檢查日期：2026-10-17 · 依 receipt `receipts/bar-execution.md`（C 類重譯含命令釋出小節；新術語待辦含「不受限結算」）

## 總評

**9.7 / 10 — Gate PASS（0 🔴 / 0 🟡 / 1 🟢）**

工單重點兩項全數過關：(1) 兩種釋出路徑（L118-123）與 execution-flow 頁的結算點（settlement point）語彙**逐詞一致**（釋出（release）／結算點（settlement point）／在途（inflight）佇列／抵達時間戳／資金費率（funding rate）結算／關閉排空），語義映射到 execution-flow 結算點表的對應列無衝突；(2) note→warning 升級完成——兩處 admonition 均為 `:::warning`（L23、L148），無殘留 note 形式，與 EN 現行（:12、:139）逐字對位。3 個 python code block 與 EN 逐位元組相同。

## 六維小節

### 1. 自洽性（10/10）

跨頁語彙機械比對（bar-execution ↔ execution-flow.md:106-120）：

| 語彙 | bar-execution（本頁） | execution-flow | 一致 |
| --- | --- | --- | --- |
| 釋出（release） | L116/119/121/123/125/127（6 處） | L109/111/237（釋出（release）） | ✓ |
| 結算點（settlement point） | L122 | L8/109/111/237/239 | ✓ |
| 在途（inflight）佇列 | L116 | L108 | ✓ |
| 資金費率（funding rate）結算 | L122-123 | L116（表格列） | ✓ |
| 關閉排空 | L123 | L117（表格列） | ✓ |
| 「另一金融商品（instrument）的市場資料不釋出較舊命令」 | L125 | L119 | ✓（語義同一） |
| portfolio 快照計時器不釋出較舊命令 | L125-127 | L114（僅同時間戳命令） | ✓ |

「不受限結算（unrestricted settlement）」路徑（L122-123）列舉的結算點（actor/strategy 計時器、資金費率結算、關閉排空）對應 execution-flow 表中「其他計時器／資金費率結算／關閉排空」三列——皆屬「釋出**所有**到期命令」的列，與「不受限」命名語義閉環。頁內用詞統一：`釋出（release）`從未與「生效／觸發」混用。

### 2. 矛盾性（10/10）

- 高風險點複核：
  - L112-113「沒有延遲模型時……立即對第 N 根 bar 收盤結算」vs L115「延遲模型會推遲」——互斥條件分支，無重疊。
  - L59-60「bar 開始時已掛的委託可在中間價格點成交 vs `on_bar` 提交的委託等四點跑完」與 L112「第 N 根 bar 的 OHLC 序列在 `on_bar(N)` 之前跑完」——同一時序事實的兩面，一致。
  - L48-49「內部聚合的 bar……不會更新 book」vs L155-173「內部 bar 聚合時序」——前者講撮合側、後者講 data engine 聚合計時器，主詞不同；L173「它**只影響內部聚合的 bar**」精確收邊。
  - L149-152 warning 內部：無原生 next-bar-open 模式、`on_bar` 用當根開盤＝前視、延遲通常對較晚 book 狀態結算——三句與 EN :140-143 逐句對應，內部自洽。
- note→warning 升級核對：EN 現行兩處均 `:::warning`（:12 無標題、:139 帶 `[Next-bar-open fills and look-ahead]` 標題）；ZH 對位（L23 無標題、L148 帶標題 `以下一根開盤價成交（fill）與前視（look-ahead）`）——形式與層級全同，無殘留 `:::note`／`[!NOTE]`。

### 3. 順序（10/10）

H2 結構與 EN 一一映射（時間戳慣例 → 處理 → OHLC 模擬 → 提交時機 → 內部聚合時序），無跳級。引擎五步驟清單（L53-57）保留 EN 重複 `1.` 樣式（與 EN :44-48 同構，符合 markdown_style 過渡規則方向）。

### 4. 自包含（10/10）

- 檔頭三連結實存；頁內無外連；corpus `link_check.py` 1835 links all resolve、`term_gate.py` 319 B-pairs 0 bare，exit 0。
- 外部引用（EUR/USD 啟發法 gist）為動機引用，形式完整。

### 5. 內容精準度（10/10）

| 宣稱（ZH 行） | 證據 |
| --- | --- |
| `bar_adaptive_high_low_ordering` venue 選項（L67） | `crates/backtest/src/config.rs:334` 欄位存在（預設 false） |
| `time_bars_build_delay` 微秒級、只影響內部聚合（L160-173） | `crates/data/src/engine/bar.rs:434` 消費；`crates/live/src/node/config.rs:106`（live 預設 `1_500` 微秒量級合理） |
| `BarDataWrangler` 未提供 `ts_init_delta`（L37-38） | `python/` 全樹 rg `ts_init_delta` 0 hit——參數確實不存在 |
| 掛單（resting order）譯名（L18） | `ai-analysis/glossary.md:141` 逐字一致 |
| 兩種釋出路徑語義（L115-127） | 與 execution-flow.md 結算點表（:111-117）逐列對得上（見六維 1） |

### 6. Signal/Noise（9.5/10）

- 導讀 L8 點出「時間戳慣例與路徑順序是兩個最影響正確性的配置點」、譯註 L177-178 濃縮前視污染與路徑敏感性兩個 failure mode——皆為不可從程式碼直接推導的判讀，high signal。
- 兩處金句 blockquote（L15-16、L74）＝corpus 慣例（README:25）。
- 🟢 唯一記錄：volume 譯作「成交（fill）量」（L12/54/64）——corpus 多數慣例（8 頁採此形 vs 2 頁「成交量」），本頁內部 3 處一致、無混用；屬 corpus 層級變異記錄，非本頁缺陷。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
| --- | --- | --- | --- |
| 🟢 | 術語（corpus 層） | L12/54/64 | volume＝「成交（fill）量」為 corpus 多數形但 glossary 未收 volume 條目，且 2 頁用「成交量」——建議 glossary 裁決收錄其一，本頁無須改動 |

## 改善建議

1. 無本頁級改動需求；volume 譯名與「不受限結算（unrestricted settlement）」（receipt 已登記待辦）一併交 glossary 維護流程裁決。
