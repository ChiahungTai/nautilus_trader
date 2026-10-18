# consistency 六維單檔檢查：data/trade_tick.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/trade_tick.md`（87 行）| **評分**: 97/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/data/trade_tick.md`（working tree 版，經 hash 驗證 = pin `55c0e82053` blob）。依 receipt `receipts/w1-data.md`（本頁 A=7：連字號/分號句讀/`AggressorSide` import 頂層化）。corpus gate 證據：`link_check` exit=0（1986 links）、`term_gate` exit=0（336 B-pairs, 0 bare），2026-10-18。

### 1. 自洽性 ✅

- 檔頭（`trade_tick.md:3`）blob 宣稱 `9652500f4ced80d646c07335696f9e0ce14b6a68`——pin 與 working tree hash 機械驗證同值。
- 行為第五條「解析與反序列化接受已棄用的 `BUYER`／`SELLER` 值；字串輸出恆為標準形式的 `BUY`／`SELL`」（`:34`）與譯註第三條（`:87`，v1 序列化值寬容＋`crates/model/src/enums.rs` deprecated 標注出處）互洽且互補。
- 導讀「回測的 trade 驅動撮合以此判定掛單（resting order）的成交（fill）」（`:8`）與行為第二條資訊驅動 bar 依賴 `aggressor_side`（`:31`）分工清楚，無角色混淆。

### 2. 矛盾性 ✅

- 行為五條（`:30-34`）與 EN（`trade_tick.md:20-25`）逐條對應；「`size` 必須為正」無弱化；「恆為標準形式」（always canonical）未被譯成可例外語氣。
- 「`trade_id` 應對該 venue 事件保持穩定（當 venue 有提供時）」＝EN "should be stable for the venue event when the venue provides one"——條件與義務層級（should/when）保留。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro → Fields → Behavior → Example（Rust→Python）→ Related guides；模板節位置同 sibling。
- 欄位表 7 列順序與 EN 完全相同（instrument_id→price→size→aggressor_side→trade_id→ts_event→ts_init）。

### 4. 自包含 ✅

- 引用全數實存：`quote_tick.md`（`:8`）、`bar.md`（`:8`、`:79`）、`data/index.md#information-driven-bars`（`:80`——EN `index.md:125` H3 實存）、glossary/README；link_check corpus 全綠。
- 譯註首條 URL 改寫宣稱（`:85`）與 EN `trade_tick.md:72` 對照屬實。

### 5. 精準度 ✅

- 欄位表 7 列型別/必填與 EN 逐字；`aggressor_side` 列舉 `BUY`、`SELL`、`NO_AGGRESSOR` 與 EN 同序。
- Rust 範例（`AggressorSide::Buy`、`TradeId::from`）與 Python 範例（`AggressorSide.BUY`、`TradeId("123456789")`——建構子非 `from_str`）與 EN 逐字一致；Python import 7 行全頂層（`:59-64`），`AggressorSide` 深層殘留 0 命中。
- 「成交量（volume 欄位）」詞對（`:22`「成交量」）與 w1-data F1 裁定及 bar.md 成稿一致。

### 6. Signal/Noise ✅

- 譯註第三條（`:87`）高信號：v1/v2 序列化相容面＋源碼級出處（deprecated serialize 標注）——對錄製資料重放場景直接相關。
- 「資料引擎（data engine）」導讀括注（`:8`）＝glossary B 詞形（標準形）；EN 引塊 1 處（`:14`）。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準度 | 24 | `trade_id` 說明「venue 指派的撮合 ID」＝EN "Venue-assigned match ID"；「match」在此譯「撮合」與導讀「撮合事件」（`:12`）一致，無需改——記錄詞形以供家族抽查。 |

### 改善建議
1. 無必改項。

### 結論
六維全部通過，無 🔴／🟡。A 類七項全數落地（blockquote 逐字、import 頂層化、連字號無感項）；BUYER/SELLER 相容語義與源碼出處準確；blob 吻合。可過 gate。
