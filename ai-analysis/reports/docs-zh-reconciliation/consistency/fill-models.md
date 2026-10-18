# Consistency 六維單檔檢查：concepts/backtesting/fill-models.md

- ZH 頁：`ai-analysis/docs-zh/concepts/backtesting/fill-models.md`（全文 204 行完整讀取，非僅 diff）
- EN 對照：`docs/concepts/backtesting/fill-models.md`（188 行）
- 對齊基準：檔頭 `55c0e82053` · EN blob `a1b1c21668db05e1ef9134385ac420f06434ea52`（`git hash-object` 實測＝檔頭聲明，**fresh**）
- 檢查日期：2026-10-17 · 依 receipt `receipts/fill-models.md`（C 節 1＝Behavior by book type；B 4；新術語待辦含 remainder-fill rule 異名）

## 總評

**9.5 / 10 — Gate PASS（0 🔴 / 0 🟡 / 1 🟢）**

工單重點三項全數過關：(1) 殘餘規則獨立性——兩處敘述（預設值不影響殘餘規則 L40-41；自訂部分成交不補足 L161）語義方向一致且未譯出任何因果，EN 的 remainder/residual 異名經譯註 4 宣告統一；(2) Behavior by book type 四 bullet 與 EN（:13-18）一一對位重構；(3) 與 fill-prices 語彙對齊——「殘餘成交（residual fill）規則」統一、滑價保價兩/三條件差異由譯註 5 顯性記錄。2 個 python code block 與 EN 逐位元組相同；11 模型表的常數已對 Rust 源碼逐項複驗。

## 六維小節

### 1. 自洽性（10/10）

- 殘餘規則語彙單一源貫徹：EN 本頁兩種拼法（:28 `residual-fill rule`、:151 `remainder-fill rule`），譯文兩處（L40-41、L161）統一為 glossary 形「殘餘成交（residual fill）規則」（glossary.md:291）——譯註 4（L203）已宣告白此異名歸一；receipt 亦登記 glossary 補註記待辦。頁內 rg 無第二種譯形。
- 「成交（fill）模型（fill model）」7 處全同形（L1/8/12/13/35/139/142）；「撮合引擎（matching engine）」5 處全同形。
- 語義分工自洽：`prob_fill_on_limit`（觸及是否成交，L165-174）vs `prob_slippage`（成交後一 tick 不利移動，L176-186）vs 交叉限價（L173「另一項獨立的撮合條件」）——三機制邊界遞進清楚，與 L20-30 行為節總覽一致。
- L2 前視防護：L43-48 warning（歷史 book 不可變＋liquidity_consumption）與 L193-196 warning（合成 book 不適用逐層消耗追蹤）互補不重疊——一個講錄製 book、一個講模型合成 book，範圍限定詞分明。

### 2. 矛盾性（10/10）

- 高風險點複核：
  - L21「`prob_slippage` 不適用（L2/L3）」vs L184「它不適用於 L2 或 L3 book」——前後兩節口徑一致。
  - L26-29 L1 行為 vs L167-186 機率參數詳解——bullet 總覽與參數節互為綱目，數值語義（0.0/0.5/1.0）兩處對位無漂移。
  - L40-41「預設值不會停用……殘餘成交規則」與譯註 1「互不影響，是兩套獨立機制」——雙重敘述同向；receipt C 節要點 3（不可譯出因果）落實：譯文用「不會停用」而無「因此改走」等因果詞。
  - L32-33「每筆 BUY 成交有 50% 機率高一 tick」+ L29「朝對委託不利的方向」——BUY 不利＝高一 tick，方向一致。
- 導讀 L8「十一個內建模型表」機械覆核：表格（L52-64）恰 11 行 ✓。

### 3. 順序（10/10）

H2 結構與 EN 一一映射（依 book 型別行為 → 可用模型 → 配置（H3 自訂模型）→ 機率參數（H3×2）→ 合成 order book），無跳級。ZH overlay（導讀/譯註）位置符合 corpus 慣例。

### 4. 自包含（10/10）

- 兩個跨頁錨點實存：`fill-prices-and-matching.md:125` `## Order book immutability`（→ L47 連結）與 `trade-execution.md:115` `## Queue position tracking`（→ L174 連結）。
- 檔頭三連結實存；corpus `link_check.py` 1835 links all resolve、`term_gate.py` 319 B-pairs 0 bare，exit 0。
- 自訂協定的方法簽名（L146-152）與 `crates/execution/src/models/fill.rs` trait 方法名逐一對得上（見下）。

### 5. 內容精準度（10/10）

11 模型表與參數宣稱對源碼逐項複驗：

| 宣稱（ZH 行） | 源碼證據（crates/execution/src/models/fill.rs） |
| --- | --- |
| TwoTier 10 單位（L58） | :735/:743 `Quantity::new(10.0, ..)` |
| ThreeTier 50/30/20（L59） | :841-881 `50.0`/`30.0`/`20.0` |
| LimitOrderPartialFill 5 單位（L60） | :962-970 `Quantity::new(5.0, ..)` |
| SizeAware 於 10 單位改變形狀（L61） | :1063 `threshold = Quantity::new(10.0, ..)` |
| CompetitionAware 1,000 單位中可配置比例（L62） | :1783（1_000）；`liquidity_factor` :1134 |
| `liquidity_factor` 範圍 `[0.0, 1.0]`、預設 `0.3`、鉗制至少一單位（L75-76） | :1171 `Self::new(1.0, 0.0, None, 0.3)` 預設 |
| 協定方法 `is_limit_filled`/`is_slipped`/`fill_limit_inside_spread`/`get_orderbook_for_fill_simulation`（L146-152） | trait 定義 :54/:61/:72/:89 名稱逐字相符 |

### 6. Signal/Noise（9/10）

- 譯註五條均為壓縮判讀：殘餘規則獨立性、分層模型的規模失真警告（含 ZH 增例「整股 vs. 加密幣」——EN 未有的合理在地化）、高低階 API 的模型協定邊界（並指 accounts-and-margin 同構限制）、remainder/residual 異名歸一、滑價條件 2-vs-3 條文差異——全部是跨頁/跨源的不可推導知識，high signal。
- 金句 blockquote（L15-16）＝corpus 慣例（README:25）。
- 🟢 唯一減分：fill model 的頁面譯形「成交（fill）模型（fill model）」與 glossary 條目「成交模型（fill model）」（glossary.md:138）不一致——corpus 6 頁用頁面形、僅 1 頁用 glossary 形，屬 glossary 條目與實踐的漂移，交 glossary 裁決（本頁遵循多數形，無須改）。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
| --- | --- | --- | --- |
| 🟢 | 術語（glossary 層） | L1/8/12 等 7 處 vs glossary.md:138 | 「成交（fill）模型（fill model）」（corpus 多數、本頁形）vs glossary「成交模型（fill model）」——條目與實踐漂移，建議 glossary 裁決後全 corpus 統一 |

## 改善建議

1. 無本頁級改動需求；fill model 譯形與 remainder-fill rule 異名註記（receipt 已登記）一併交 glossary 維護流程裁決。
