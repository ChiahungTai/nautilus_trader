# consistency 六維單檔檢查：data/option_greeks.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/option_greeks.md`（100 行）| **評分**: 94/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/data/option_greeks.md`（working tree 版，經 hash 驗證 = pin `55c0e82053` blob）。依 receipt `receipts/w1-data.md`（本頁 A=3：連字號正規化，ZH blockquote 逐字更新）。corpus gate 證據：`link_check` exit=0（1986 links）、`term_gate` exit=0（336 B-pairs, 0 bare），2026-10-18。

### 1. 自洽性 🟡（譯註一條事實已過時；其餘 ✅）

- 檔頭（`option_greeks.md:3`）blob 宣稱 `bb539752941aabfb05943dda9c0b72a70870e706`——pin 與 working tree hash 機械驗證同值。
- **譯註第四條（`:100`）宣稱「隱含波動率（implied volatility）」「未平倉量（open interest）」「計價單位（numeraire）」為本頁新引入詞、尚未登錄 glossary**——對照現行 `ai-analysis/glossary.md:191-193`，三詞**已登錄**（implied volatility／open interest／numeraire 詞對俱在）。該譯註寫成時屬實（w1-data 新術語待辦），其後 glossary 批次已收編，譯註未同步——事實宣稱現已過時。
- 其餘自洽：欄位表 `greeks` 列「個別 float」（`:22`）與行為第二條（`:34`）及譯註第三條（`:99`）三處一致（Rust struct vs Python separate floats 不對稱）。

### 2. 矛盾性 ✅

- 行為三條（`:33-35`）與 EN（`option_greeks.md:24-28`）逐條對應；dereference、建構子引數、ATM/delta 窗口三事實無反轉。
- `convention` 列必填欄位標「預設」（`:21`＝EN "Default"）與 EN 一致，未誤標 Required。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro → Fields → Behavior → Example（Rust→Python）→ Related guides；模板節位置同 sibling。
- 欄位表 10 列順序與 EN 完全相同（instrument_id→convention→greeks→mark_iv→bid_iv→ask_iv→underlying_price→open_interest→ts_event→ts_init）。

### 4. 自包含 ✅

- 引用全數實存：`concepts/greeks.md`（`:8`、`:90`）、`concepts/options.md#optiongreeks-data-type`（`:8`、`:91`——EN `options.md:408` `## OptionGreeks data type` H2 實存，anchor 有效）、glossary/README；link_check corpus 全綠。
- 譯註首條 URL 改寫宣稱（`:96`）與 EN `option_greeks.md:85` 對照屬實。

### 5. 精準度 ✅

- 欄位表 10 列型別/必填與 EN 逐字（`Option<f64>`/`float \| None`×5、`GreeksConvention`、`OptionGreekValues`/Separate floats）。
- Rust struct literal（含 `OptionGreekValues` 巢狀、`Some(...)`×6）與 Python 建構子（個別 float 引數）與 EN 逐字一致（`0.51`/`0.0002`/`12.5`/`-3.2`/`0.1`、`0.55`/`0.54`/`0.56`、`65_000.0`、`120.0`）。
- 正文連字號正規化（venue-provided ×2、delta-based）已反映：ZH 譯文「venue 提供的」「以 delta 為基準的」語義涵蓋，blockquote（`:14`）為 EN 現行逐字。

### 6. Signal/Noise ✅

- 譯註第三條（`:99`）高信號：Rust/Python 建構面不對稱＋對應欄位表欄位——EN 原文分散在表格與行為節，譯註收攏為單點知識。
- EN 引塊 1 處（`:14`）；ATM 保留英文並附 at-the-money 註記（`:100`）處置得當。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽 | 100 | 譯註宣稱三詞「尚未登錄 glossary」已過時——`glossary.md:191-193` 現已收錄 implied volatility／open interest／numeraire 詞對。事實宣稱與現行 glossary 矛盾（寫成時屬實、glossary 批次後未回改）。 |
| 🟢 | 自洽（家族） | 8 | 導讀裸英文「data engine」詞形（家族調和清單，同群 5 頁）。 |

### 改善建議
1. （🟡）`:100` 譯註改寫為「三詞已登錄 glossary（`glossary.md:191-193`）」或刪去「尚未登錄」子句（ATM 保留英文部分可留）。
2. （🟢 家族）併入 data engine 詞形家族裁決。

### 結論
六維中五綠一黃：唯一 🟡 為譯註事實過時（glossary 已收編三詞、譯註未同步），屬單行可修的陳述性債；其餘全過——10 列欄位表、雙語範例、anchor（#optiongreeks-data-type）逐項吻合。修完 🟡 可過 gate。
