# consistency 六維單檔檢查：data/instrument_close.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/instrument_close.md`（78 行）| **評分**: 96/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/data/instrument_close.md`（working tree 版，經 hash 驗證 = pin `55c0e82053` blob）。依 receipt `receipts/w1-data.md`（本頁 A=4：U+2011 連字號正規化＋分號→句號，譯文 blockquote 逐字更新）。corpus gate 證據：`link_check` exit=0（1986 links）、`term_gate` exit=0（336 B-pairs, 0 bare），2026-10-18。

### 1. 自洽性 ✅

- 檔頭（`instrument_close.md:3`）blob 宣稱 `1abb8cd1093763c34529a6faff146e8db5d67f48`——pin 與 working tree hash 兩方機械驗證同值，逐字吻合。
- W1 的 EN 標點正規化（分號→句號）已反映在 ZH 引塊（`:14` "The close price is reference data. It does not imply a trade occurred at that price."＝EN `instrument_close.md:20` 現行句式，兩句點）。
- 譯註「close_price 可能是結算價而非可成交價」（`:78`）與欄位表 `close_price` 說明「收盤價或結算價」（`:21`）及行為第三條（`:30`）三處一致，無語義漂移。

### 2. 矛盾性 ✅

- 行為三條（`:28-30`）與 EN（`instrument_close.md:18-20`）逐條對應；「參考資料、不代表交易」條件無反轉。
- 導讀「收盤僅是參考資料，不代表發生過交易」（`:8`）與正文/行為同義複述一致。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro → Fields → Behavior → Example（Rust→Python）→ Related guides；模板節位置同 sibling。
- 欄位表 5 列順序與 EN 相同（instrument_id→close_price→close_type→ts_event→ts_init）。

### 4. 自包含 ✅

- 引用全數實存：`instrument_status.md`（`:8`、`:69`）、`instruments/` 目錄（`:70`，`docs/concepts/instruments/` 存在）、glossary/README；link_check corpus 全綠。
- 譯註首條 URL 改寫宣稱（`:75`）與 EN `instrument_close.md:62` 對照屬實。

### 5. 精準度 ✅

- 欄位表 5 列型別/必填與 EN 逐字；`close_type` 列舉值 `END_OF_SESSION`／`CONTRACT_EXPIRED` 與 EN 同序同形。
- Rust 範例（`InstrumentCloseType::EndOfSession`）與 Python 範例（`InstrumentCloseType.END_OF_SESSION`）與 EN 逐字一致（`ESM4.XCME`、`5325.25`、時間戳對）；無深層 import 殘留、無 U+2011。

### 6. Signal/Noise ✅

- 譯註第三條（`:78`）為高信號補充：到期結算價不可假設可成交——對回測撮合假設的直接警示，EN 無此句但未改變事實方向（EN 僅說 reference data；ZH 補充其回測意義，屬譯註職能）。
- EN 引塊 1 處（`:14`）；導讀雙類收盤（時段結束/合約到期）分流清晰。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（家族） | 8 | 導讀裸英文「data engine」詞形（同 index_price_update 項；家族調和清單）。 |

### 改善建議
1. （🟢 家族）併入 data engine 詞形家族裁決（見 data-index-price-update 報告同項）。

### 結論
六維全部通過，無 🔴／🟡。A 類標點正規化落地完整、blob 吻合、範例逐字一致。可過 gate。
