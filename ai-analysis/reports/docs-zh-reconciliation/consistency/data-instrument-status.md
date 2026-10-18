# consistency 六維單檔檢查：data/instrument_status.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/instrument_status.md`（90 行）| **評分**: 96/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/data/instrument_status.md`（working tree 版，經 hash 驗證 = pin `55c0e82053` blob）。依 receipt `receipts/w1-data.md`（本頁 A=5：連字號 ×4＋Python import `model.enums` 深層→頂層）。corpus gate 證據：`link_check` exit=0（1986 links）、`term_gate` exit=0（336 B-pairs, 0 bare），2026-10-18。

### 1. 自洽性 ✅

- 檔頭（`instrument_status.md:3`）blob 宣稱 `5078558d62fa432c7d7c01e9fdd3f6384c0822de`——pin 與 working tree hash 機械驗證同值。
- Python 範例 import（`:63` `from nautilus_trader.model import MarketStatusAction`）與譯註宣稱（`:88`「EN @ `55c0e82053` 已改為頂層」）互相印證，正文無 `model.enums` 殘留（rg 0 命中）。
- 導讀「`on_instrument_status(...)` 回呼（callback）消費」（`:8`）與行為第三條（`:34`）一致。

### 2. 矛盾性 ✅

- 行為三條（`:32-34`）與 EN（`instrument_status.md:22-25`）逐條對應；「正規化高層狀態 vs venue 專屬細節」的分工（`:33`）無角色反轉。
- 譯註「`None` 語意是 venue 未提供而非 `False`」（`:89`）與欄位表三個布林說明「已知時」（`:26-28`＝EN "when known"）一致，未製造新語義。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro → Fields → Behavior → Example（Rust→Python）→ Related guides；模板節位置同 sibling。
- 欄位表 9 列順序與 EN 完全相同（必填 4 列在前：instrument_id→action→ts_event→ts_init；選填 5 刣在後：reason→trading_event→is_trading→is_quoting→is_short_sell_restricted）。

### 4. 自包含 ✅

- 引用全數實存：`instrument_close.md`（`:8`、`:80`）、`instruments/`（`:81`）、glossary/README；link_check corpus 全綠。
- 譯註首條 URL 改寫宣稱（`:86`）與 EN `instrument_status.md:73` 對照屬實。

### 5. 精準度 ✅

- 欄位表 9 列型別/必填/預設與 EN 逐字（`Option<Ustr>`/`str \| None`/`None`、`Option<bool>`/`bool \| None`/`None` 五列全對）。
- Rust 範例 11 個引數（含 `Some(...)` 包裹 ×5）與 Python 範例（`reason="Normal trading"`、`trading_event="MARKET_OPEN"`、`is_trading=True`、`is_quoting=True`、`is_short_sell_restricted=False`）與 EN 逐字一致；Rust `enums::MarketStatusAction` import 路徑（EN 亦為深層 `enums::`，Rust 面非 Python 頂層化範圍）逐字同步。

### 6. Signal/Noise ✅

- 譯註第三、四條（`:89-90`）高信號：None≠False 的未知/否定區分（fail-fast 精神）、跨 venue 比對以正規化 `action` 為準——皆非 EN 顯式內容但方向忠實。
- EN 引塊 1 處（`:14`）；狀態列舉（盤前/交易中/暫停/收盤/放空限制）首現括注齊全。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（家族） | 8 | 導讀裸英文「data engine」詞形（家族調和清單，同前兩頁項）。 |

### 改善建議
1. （🟢 家族）併入 data engine 詞形家族裁決。

### 結論
六維全部通過，無 🔴／🟡。import 頂層化落地、9 列欄位表逐欄吻合、雙語範例逐字一致。可過 gate。
