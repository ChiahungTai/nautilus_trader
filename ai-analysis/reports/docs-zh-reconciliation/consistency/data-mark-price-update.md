# consistency 六維單檔檢查：data/mark_price_update.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/mark_price_update.md`（73 行）| **評分**: 93/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/data/mark_price_update.md`（working tree 版）。本頁**未列入** W1 data 批（wave-plan drift 0/0），故檔頭仍為舊 baseline 形式——此為本報告主要檢查點。corpus gate 證據：`link_check` exit=0（1986 links）、`term_gate` exit=0（336 B-pairs, 0 bare），2026-10-18。

### 1. 自洽性 🟡（檔頭形式偏離家族慣例；內容自洽 ✅）

- **檔頭（`mark_price_update.md:3`）＝`最後對齊 2b5a5534e4`，無 `EN blob:` 行**——與 data/ 群 W1 批 10 頁（一律 `55c0e82053`＋blob）形式不一致。內容面機械驗證**零漂移**：`git diff 2b5a5534e4..55c0e82053 -- docs/concepts/data/mark_price_update.md` 輸出為空；`git rev-parse 55c0e82053:…` = `git hash-object docs/concepts/data/mark_price_update.md` = `6c764ef28d110b6fc1f275b155d0a40338eb0b79`——即宣稱的對齊狀態**事實為真**（2b5a5534e4 時點內容 = pin 內容 = working tree 內容），缺的只是形式（pin 代碼＋blob 行），讀者無法用家族標準形式機械複核。
- 旁證：pilot `funding_rate_update.md`（同衍生性商品三件套）亦無 blob 行（檔頭僅 `最後對齊 55c0e82053`）——blob 行慣例係 W1 批才定形，mark_price_update 連 baseline 都停在 pilot 前形態。同群 14 頁中僅此 1 頁 baseline 非 `55c0e82053`。
- 內容自洽：導讀（`:8`）「按商品快取」與行為首條（`:27`）一致；正文（`:12`）保證金/強平/未實現損益三用途與譯註第三條（`:73`）的 liquidation 語境說明互洽。

### 2. 矛盾性 ✅

- 行為三條（`:27-29`）與 EN（`mark_price_update.md:17-20`）逐條對應；第二條（回測餵入標記價格對齊 venue 行為）為 W1 期間 EN 既有的關鍵句，ZH 與 EN 引塊（`:14`）三處一致，無語義反轉。
- 與 index_price_update.md 的分工（index=外部指數→推導 mark）兩頁互相指向（本頁 `:64`↔對頁 `:65`），角色描述一致。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro → Fields → Behavior → Example（Rust→Python）→ Related guides；模板節位置同 sibling。
- 欄位表 4 列順序與 EN 相同（instrument_id→value→ts_event→ts_init）——與 index_price_update 頁同構（EN 兩頁本身同構）。

### 4. 自包含 ✅

- 引用全數實存：`index_price_update.md`（`:8`、`:64`）、`funding_rate_update.md`（`:8`、`:65`）、execution/index（`:73` 譯註連結）、glossary/README；link_check corpus 全綠。
- 譯註首條 URL 改寫宣稱（`:70`）與 EN `mark_price_update.md:57` 對照屬實。

### 5. 精準度 ✅

- 欄位表 4 列與 EN 逐字；Rust／Python 範例（`65000.10`、`BTCUSDT-PERP.BINANCE`）與 EN 逐字一致；Python import 頂層（`:50-52`）與 EN 同形，無深層殘留。
- 正文引塊（`:14`）＝EN 行為第二條原文逐字（可 grep 錨點）。

### 6. Signal/Noise ✅

- 譯註第三條（`:73`）高信號：liquidation 譯名系聯（execution 頁家族）＋「liquidation checks」語境定義（維持保證金門檻判定）；導讀給出回測餵入 mark price 的動機。
- EN 引塊 1 處；無裸 URL（API 參考 URL 為宣告過的改寫）。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（檔頭） | 3 | baseline 停在 `2b5a5534e4` 且無 `EN blob:` 行，偏離家族定形慣例（W1 批 10 頁＋bt 兩頁均為 `55c0e82053`＋blob）。內容零漂移已機械證實（diff 空、三方 hash 同值 `6c764ef2…`），屬形式債非內容債；Final 全集閉合前建議補一行形式對齊（讀作 `最後對齊 55c0e82053 · EN blob: 6c764ef28d110b6fc1f275b155d0a40338eb0b79`）。 |
| 🟢 | 自洽（家族） | 8 | 導讀裸英文「data engine」詞形（家族調和清單，同群 5 頁）。 |

### 改善建議
1. （🟡）檔頭補 pin＋blob 形式對齊（內容零變更，機械一行）；funding_rate_update.md 的無 blob 行可順同批處理（該頁已有 consistency 報告，此處僅記錄）。
2. （🟢 家族）併入 data engine 詞形家族裁決。

### 結論
六維中五綠一黃：唯一 🟡 為檔頭形式偏離（內容零漂移已機械證實，非翻譯問題）；其餘維度全過——行為三條、範例、欄位表與 EN 逐字吻合。補完檔頭形式後可過 gate。
