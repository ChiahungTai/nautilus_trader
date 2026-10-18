# Consistency 六維單檔檢查：concepts/backtesting/apis-and-runs.md

- ZH 頁：`ai-analysis/docs-zh/concepts/backtesting/apis-and-runs.md`（全文 288 行完整讀取，非僅 diff）
- EN 對照：`docs/concepts/backtesting/apis-and-runs.md`（279 行）
- 對齊基準：檔頭 `55c0e82053` · EN blob `6a0ea07b54c0e8d47a67a1eed5f05170c738e674`（`git hash-object` 實測＝檔頭聲明，**fresh**）
- 檢查日期：2026-10-17 · 依 receipt `receipts/apis-and-runs.md`（A 2／B 2／C 3／無 diff 5）

## 總評

**9.5 / 10 — Gate PASS（0 🔴 / 0 🟡 / 1 🟢）**

工單重點三項全數過關：(1) Input ownership／就緒條件鏈完整——`sort=True` 預設就緒 → `sort=False` 標記未就緒 → 後續 `add_data(..., sort=True)` 或 `sort_data()` 恢復、`sort_data()` 冪等，條件鏈與 EN 逐句對應；(2) Order book delta replay 新節（L161-193）與 EN 逐句對齊且與 `crates/backtest/src/node.rs` 行為相符；(3) code 9/9——9 個 python code block 與 EN **逐位元組相同**（difflib 全比對 0 差異）。

## 六維小節

### 1. 自洽性（10/10）

- 兩層解法框架前後一致：導讀 L8「低階解是 `run(streaming=True)` 迴圈、高階解是 `chunk_size` 自動分塊——同一問題的兩層解法」＝譯註 L284 的複述，與正文 L79-97（串流迴圈）＋L157（`chunk_size` 串流）三方吻合。
- `reset()`／`clear_strategies()`／`clear_data()` 語義分工（L218-233 vs L279-280 vs 譯註 L285）無重疊矛盾：reset 保資料與註冊、clear_strategies 換策略、clear_data 換資料集。
- `shutdown_on_error` 範圍限定詞一致：L206「不會中止行程」、L210-211「Rust 日誌器……仍會請求關閉／Python `logging.error(...)` 不會」、L213「新的 kernel 執行開始時重置」——與譯註 L286 的「只對 Rust 日誌器生效」口徑統一。
- `fee_model` 歸屬敘述三處一致（L153-155 正文、L287 譯註、L124-134 code sample 的 venue 層級配置）。

### 2. 矛盾性（10/10）

- 逐句掃描無互斥陳述。高風險點複核：
  - L61-63 就緒條件：`sort=False` 標記未就緒 vs L72 `sort_data()` 冪等——非矛盾，鏈上兩個不同環節。
  - L92-93 `run(streaming=True)`「不會終結 trader」vs L206 shutdown「停止 trader」——不同機制（串流暫停 vs 錯誤關閉），範圍限定詞分明。
  - L163「預設批次重放」vs L184「`batch_deltas=False` 可逐筆重放」——預設與覆寫關係，與 node.rs:680 `config.batch_deltas() && data_type == OrderBookDelta` 相符。
- `code 9/9` 機械複驗：兩版各 18 個 fence＝9 block，內容 0 差異（python difflib）。

### 3. 順序（10/10）

H2 結構與 EN 一一映射（選擇層級 → 低階 →〔資料載入／串流〕→ 高階 →〔delta replay〕→ 錯誤關閉 → 重複執行 →〔全新 node／reset 重用〕），無跳級；ZH overlay（導讀 L6／譯註 L282）位置符合 corpus 慣例。Order book delta replay 新節位於高階 API 末尾、`chunk_size` 段（L157）之後，與其消費者（catalog 資料配置）的敘述順序合理。

### 4. 自包含（10/10）

- 檔頭三連結（原文 EN、glossary、README）與 L214 關閉語義連結全存在：EN `execution-flow.md:181` `### Shutdown semantics` → 錨點 `#shutdown-semantics` 有效（ZH 頁連 EN 原文＝corpus 慣例，execution-flow.md:191 反向連回本頁 `#shutdown-on-error`，互指對稱）。
- corpus `link_check.py`：1835 links all resolve，exit 0。
- 術語機械閘 `term_gate.py`：319 strict B-pairs、0 bare，exit 0。

### 5. 內容精準度（10/10）

抽樣四項技術宣稱全數對上源碼：

| 宣稱（ZH 行） | 源碼證據 |
| --- | --- |
| `drop_instruments_on_reset=False` 預設（L232-233） | `crates/backtest/src/engine.rs:149` 強制設 false（測試 `test_new_forces_drop_instruments_on_reset_false` 於 :4472） |
| `chunk_size` 有效範圍 `[1, 1_000_000]`（L157） | `crates/backtest/src/config.rs:60` `MAX_BACKTEST_CHUNK_SIZE = 1_000_000`；:1162-1166 range 驗證 |
| `batch_deltas=False` 逐筆重放（L184）；缺 `F_LAST` 執行失敗指名 instrument（L178-179） | `crates/backtest/src/config.rs:843` 欄位存在；`node.rs:680` 分支、`node.rs:827` 錯誤訊息建議 `batch_deltas = false` |
| 低階無 `add_data_iterator()`（L96） | 全 python/ 與 crates/ rg 0 hit（方法確實不存在） |

### 6. Signal/Noise（9/10）

- 譯註五條均為壓縮判讀（兩層解法、reset/clear 分工、shutdown_on_error 邊界、fee_model 歸屬、F_LAST 硬規則）而非正文複述——high signal。
- 🟢 唯一減分：譯註 L288「`F_LAST` 硬規則見 data 索引頁」是**無連結**的散文指標，讀者須自行定位 `ai-analysis/docs-zh/concepts/data/index.md`；而對方頁（data/index.md:55）反向連回本頁 `#order-book-delta-replay` 用的是完整 markdown 連結——雙向指涉形式不對稱。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
| --- | --- | --- | --- |
| 🟢 | 自包含/S-N | L288 | 「見 data 索引頁」散文指標無連結；建議改為 corpus 慣例 markdown 連結（`ai-analysis/docs-zh/concepts/data/index.md` 或 EN 原文路徑），與 data/index.md:55 的反向連結對稱 |

## 改善建議

1. 譯註 L288 的「data 索引頁」改為 `[data 索引](<路徑>)` 形式連結（單行改動，可併入下次本頁對帳）。
