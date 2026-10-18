# consistency 六維單檔檢查：data/index_price_update.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/index_price_update.md`（74 行）| **評分**: 96/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/data/index_price_update.md`（working tree 版，經 hash 驗證 = pin `55c0e82053` blob）。依 receipt `receipts/w1-data.md`（本頁 B=1：行為首條新增 cached-by-instrument 句）。corpus gate 證據：`link_check` exit=0（1986 links）、`term_gate` exit=0（336 B-pairs, 0 bare），2026-10-18。

### 1. 自洽性 ✅

- 檔頭（`index_price_update.md:3`）blob 宣稱 `33de094e5f7d11720d4fa388247071be2a32158c`——`git rev-parse 55c0e82053:…` 與 `git hash-object`（working tree）皆同值，逐字吻合。
- W1 新增句「指數價格（index price）收到時會按金融商品（instrument）快取」（`:27`）置於行為首條，鏡像 EN `index_price_update.md:17` 首條位置；與導讀「由 venue 端 adapter 發布、data engine 分派」（`:8`）不衝突。
- 譯註第三條（`:74`）「指數」雙義消歧（價格標的 vs `IndexInstrument` 商品型別）與導讀的衍生性商品三件套定位（`:8`）互洽。

### 2. 矛盾性 ✅

- 行為四條（`:27-30`）與 EN 四條（`index_price_update.md:17-20`）逐條對應，無否定詞/條件反轉；「不代表發生過任何交易」（`:28`）與正文引塊（`:14`）同一事實的兩處表述一致。
- 正文（`:12`）「venue 通常以指數價格計算標記價格、資金費用或結算值」與 mark_price_update 頁的分工描述（該頁導讀/正文）跨頁一致，無角色混淆。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro → Fields → Behavior → Example（Rust→Python）→ Related guides；ZH 模板節（導讀 `:6`／譯註 `:69`）位置同 sibling。
- 欄位表 4 列順序與 EN 相同（instrument_id→value→ts_event→ts_init）。

### 4. 自包含 ✅

- 引用全數實存：`mark_price_update.md`（`:8`、`:65`）、`funding_rate_update.md`（`:8`、`:66`）、glossary/README（檔頭）；link_check corpus 全綠覆蓋。
- 譯註首條 URL 改寫宣稱（`:71`）與 EN `index_price_update.md:57` 站內路徑對照屬實。

### 5. 精準度 ✅

- 欄位表 4 列型別/必填與 EN 逐字；行為 bullet 4「以金融商品（instrument）ID 與價格精度詮釋資料（metadata）儲存」= EN "instrument ID and price precision metadata" 無弱化。
- Rust／Python 範例與 EN 逐字一致（`BTCUSDT-PERP.BINANCE`、`64995.50`、時間戳對）；頂層 import（`nautilus_trader.model`）與 EN 同形，無深層路徑殘留（rg 0 命中）。

### 6. Signal/Noise ✅

- 譯註三條皆有效：URL 改寫慣例（`:71`）、import 狀態（`:73`）、Index 雙義消歧（`:74`——非顯而易見知識，防讀者誤連 instruments/ 群）。
- 導讀給出三件套（index/mark/funding）分流；EN 引塊 1 處（`:14`）屬模板慣例。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（家族） | 8 | 導讀用裸英文「data engine」，同群 quote_tick/trade_tick 導讀用「資料引擎（data engine）」（glossary B 表 `glossary.md:70` 詞形）。term_gate 不攔（檢查方向為 ZH 詞需括注，非禁裸 EN），屬家族詞形調和項——與 EP「家族調和待裁決清單」同類。 |

### 改善建議
1. （🟢 家族）「data engine」導讀詞形併入 EP 家族調和清單統一裁決（bare EN vs 資料引擎（data engine）），本群受影響 5 頁：index_price_update／mark_price_update／instrument_close／instrument_status／option_greeks。

### 結論
六維全部通過，無 🔴／🟡。blob 逐字吻合、W1 新增句位置與句式正確、範例逐字一致；唯一 🟢 為家族級 data engine 詞形（非本頁可獨立裁決）。可過 gate。
