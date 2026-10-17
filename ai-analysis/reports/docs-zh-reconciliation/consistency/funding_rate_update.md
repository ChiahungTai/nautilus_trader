# consistency 六維單檔檢查：funding_rate_update.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/funding_rate_update.md` | **評分**: 96/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/data/funding_rate_update.md`；技術宣稱逐項對照 Rust/回測原始碼機械驗證。檢查日期：2026-10-17。

### 1. 自洽性 ✅
- 術語與 `ai-analysis/glossary.md:144`（funding / funding rate → 資金費用（funding）／資金費率（funding rate））一致：「資金費率（funding rate）」「資金費用（funding）間隔」全篇統一，無混用。
- 「金融商品（instrument）」「venue（交易場所）」等 EN 註記格式全篇一致（欄位表、行為、譯註均同款式）。
- 正文「當 venue 有發布時，它還可以攜帶…」與行為第 4 條「只有在 venue 有發布時才使用 `interval` 與 `next_funding_ns`」互補不矛盾；與欄位表 `None` 預設一致。

### 2. 矛盾性 ✅
- 未發現任何互相矛盾的陳述。欄位表（`interval`/`next_funding_ns` 預設 `None`）↔ 範例（兩者皆給值）↔ 行為（venue 發布時才使用）三者自洽。
- 「參考資料、不代表支付已套用」出現兩次（正文 EN 引塊＋行為中譯），屬 docs-zh 模板慣例（`mark_price_update.md` 同款：EN 關鍵句引塊＋行為節譯文），非矛盾、無語義漂移。

### 3. 順序 ✅
- 章節結構 h1 → 導讀 → 正文 → 欄位 → 行為 → 範例 → 相關指南 → 譯註，全部 h2，無跳級；EN 原文四節（Fields/Behavior/Example/Related guides）全數覆蓋且順序保持，docs-zh 模板增補節（導讀/譯註）位置與 sibling 一致。
- 無編號斷序問題（全篇無編號章節）。

### 4. 自包含 ✅
- 全部 10 個連結機械驗證（Python `Path.resolve()` 逐一解析）：9 個站內相對連結全數存在——含檔頭 `../../../glossary.md` → `ai-analysis/glossary.md`、`../../../README.md` → `ai-analysis/README.md`、`../../../../docs/concepts/backtesting/accounts-and-margin.md` 等原文連結。
- 相對前綴深度符合專案成文慣例（`ai-analysis/README.md:22`：子目錄鏡像頁連 glossary/README 用 `../../../`、連原文用 `../../../../docs/...`）。
- 外部連結 `https://nautilustrader.io/docs/python-api-latest/model/data.html` 實測可達且確有 `FundingRateUpdate` class 文檔（非 404）。
- 讀者無需額外資訊：關鍵術語皆帶 EN 註記並可循 glossary 查證。

### 5. 精準度 ✅
逐項對照原始碼驗證，全部吻合：
- 欄位表六欄與 `crates/model/src/data/funding.rs:40-53` 完全一致（含 `Option<u16>`／`Option<UnixNanos>`）。
- 必填/預設欄與 pyo3 簽名 `crates/model/src/python/data/funding.rs:47`（`(instrument_id, rate, ts_event, ts_init, interval=None, next_funding_ns=None)`）一致。
- Rust 範例：`new()` 參數序（instrument_id, rate, interval, next_funding_ns, ts_event, ts_init）與 `funding.rs:77-84` 一致；`InstrumentId::from(&str)`（`funding.rs:167` 測試使用）、`UnixNanos::from(u64)`、`rust_decimal::Decimal` import 皆存在。
- Python 範例：`InstrumentId.from_str` 存在（`crates/model/src/python/identifiers/instrument_id.rs:130`）；`nautilus_trader.model` 頂層模組與 pyclass module 屬性（`funding.rs:34`）一致，屬 v2 慣例。
- 跨 tab 一致：`Decimal::new(1, 4)` = 0.0001 = Python `Decimal("0.0001")`，時間戳兩 tab 相同。
- 行為宣稱：「相等與雜湊使用 instrument ID、費率、間隔與下一次 funding 時間」——`funding.rs:55-72` 的 `PartialEqual`/`Hash` 確實僅用這 4 欄位（不含 `ts_event`/`ts_init`），譯文如實；「按 instrument 快取」——`crates/common/src/cache/api.rs:1293-1300` 有 `funding_rates(instrument_id)` 等按商品鍵存取。
- 譯註回測語義：無邊界更新不排結算（`crates/backtest/src/exchange.rs:1215-1220` 直接 return）、有邊界時於邊界時間戳結算且 `funding_settlements` 集合防重（「發出一次」屬實，`exchange.rs:1223-1225, 1264-1284`）、`FundingSettlement` 由 `exchange.rs:1494` 建立——全數屬實。
- 對齊宣稱：EN blob `80bd363b64…` 與 `git hash-object docs/concepts/data/funding_rate_update.md` 實算一致（freshness 宣稱準確）；commit `55c0e82053` 存在。

### 6. Signal/Noise ✅
- High Signal 充分：譯註第 3 條（`next_funding_ns` 結算邊界語義、無邊界僅作 strategy 資料）是對照程式碼驗證過的非顯而易見資訊，對回測學習者價值高；導讀將本頁定位於衍生性商品參考資料家族並連向回測保證金脈絡。
- Low Noise 控制良好：範例各約 10 行、與 EN 原文逐字同構（翻譯忠實性要求）；欄位表屬參考核心非贅餘簽名；檔頭對齊 metadata 與譯註屬 docs-zh 模板慣例（sibling 同款）。
- 引用語法：10 個連結均為 `[描述](path)` 形，無裸 URL、無損壞語法。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | Signal/Noise | 24 | 表格 cell `` `next_funding_ns`| `` 管線前缺空格（EN 原文有空格）；Markdown 渲染不受影響，純排版。 |
| 🟢 | 自包含 | 76 | 譯註引「同 execution.md／strategies.md 慣例」——`strategies.md` 存在且確有 7 處同款 URL 改寫，但 `execution.md` 檔名不精確：實際為 `execution/index.md`（亦有 2 處同款改寫）。慣例宣稱實質為真，僅檔名寬鬆指稱，非 markdown link 故不構成斷鏈。 |
| 🟢 | 精準度 | 42-49, 58-65 | 範例數值語義：`interval=480`（分鐘，即 8 小時）但 `next_funding_ns − ts_event = 8×10⁶ ns`（8 毫秒），量級不一致；係 EN 原文原有數值逐字繼承，譯文忠實、非譯者引入。可考慮加譯註說明數值僅示意。 |
| 🟢 | 精準度 | 79 | 譯註「`next_funding_ns` 是結算邊界」未提 fallback：`next_funding_ns` 為 None 但 `interval` 存在且 `ts_event` 落在 interval 網格時，回測會以 `ts_event` 推導邊界（`exchange.rs:1585-1600`）。原文「不帶邊界的更新」措辭精確無誤導，僅屬可補充的非顯而易見行為。 |

### 改善建議
1. （🟢 可選）第 24 行 cell 補空格對齊 EN 原文排版。
2. （🟢 可選）譯註第 76 行將「execution.md」改為 `execution/index.md` 以利讀者定位。
3. （🟢 可選）於譯註補一句：範例中 interval 與 next_funding 時間差僅為示意；以及（若欲完整）interval 網格對齊時可替代 `next_funding_ns` 推導邊界的 fallback 行為，指向 `crates/backtest/src/exchange.rs` 的 `funding_boundary`。

### 結論
六維全部通過，無 🔴／🟡 問題。譯文與 EN 原文（blob `80bd363b` 現行版）逐節對齊，所有技術宣稱（欄位、簽名、相等/雜湊、快取、回測結算語義）經原始碼機械驗證屬實，連結全數有效。可過 gate。
