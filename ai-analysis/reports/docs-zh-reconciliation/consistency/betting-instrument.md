# consistency 六維單檔檢查：concepts/instruments/betting_instrument.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/betting_instrument.md` | **評分**: 91/100

檢查基準：全文完整讀取（178 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/betting_instrument.md`（164 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+3/−8，與 wave-plan 底冊一致）逐 hunk 核對——本頁僅家族共通項（receipt 逐頁表）；W1 instruments-A 批 receipt 家族共通變更表複核；欄位表 35 列逐 cell 對照（欄位名序列程式比對＋欄寬量測）；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `06a67b1fb458d00903afdf1714d30d136dec5f36`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（程式比對 35/35 列，instrument_id…ts_init）；`maker_fee`/`taker_fee` 列零殘留（僅譯註 177 行 v2 變更說明——預期保留）。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）——Rust 保留 `rust_decimal_macros::dec`（margin_init/margin_maint 仍用 dec!，與 receipt「其餘 6 頁 margin 仍用 dec!」宣稱一致）。
- 殘留掃描：U+2011/NBSP/零寬/BitMEX 全 0 命中；`*註：`（舊格式）0 命中（`**註**：` 新形在場，57 行）。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 7 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-A 批 receipt 家族共通變更複核）

| # | 家族模式 | 判定 | 獨立證據 |
|---|---|---|---|
| F1a | 欄位表刪 `maker_fee`/`taker_fee` | PASS | 35 列與 EN 1:1，費率列零殘留（上節） |
| F1b | 範例刪費率行 | PASS | code block 逐位元組同 EN（Rust builder 無 `.maker_fee()`/`.taker_fee()`；Python 無對應 kwargs）；`dec!` import 保留（margin 用途） |
| F2 | `*Note:*`→`**Note**:` | PASS | ZH 57 行「**註**：Python 建構子使用 `instrument_id`。Rust 將同一值儲存為 `id`。」——粗體導語＋句號分句鏡像 EN 49 |
| F4b | Adapters 改敘述句（單 adapter：betting） | PASS | ZH 166 行「[Betfair](…) adapter 會為體育博彩市場建立或消費 `BettingInstrument` 金融商品（instrument）。」——bullet 摺入句中＝A 批建立譯形 |

### 1. 自洽性 ✅（表格欄寬除外）

- 「投注選項（selection）」（9、13、36、37、62 行）、「參賽方（runner）」（36、37、62 行）全頁統一；「博彩金融商品（instrument）」譯名與 H1 一致。
- Betfair 層級術語對照（譯註 1：event type→competition→event→market→selection）與欄位表 `event_type_*`/`competition_*`/`event_*`/`market_*`/`selection_*` 五組欄位一一對應、無變體。
- 正文（13 行）與導讀（9 行）對「價格、數量、限制、保證金與費用」列舉同序。
- 表格欄寬：2 單格溢出（見 🟡）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：欄位表 `margin_init`/`margin_maint` 預設 `1` vs 行為「保證金預設為一，因為下注通常需預留全部注金」——表列預設值與行為解說互證一致（EN 42-43/56 同構）。
- Python 範例僅給 `min_notional=Money(1, GBP)` 而表格預設 `None`——範例為顯式給值、非矛盾（EN code 同構）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（13，含實例句 15）、Fields→欄位（17）、Behavior→行為（59）、Example→範例（66）、Adapters（164）、Related guides→相關指南（168）。
- `**註**` 位於表格後＝EN 49 位置；ZH 增設節位置與 instruments 家族模板一致：導讀（7）、譯註（173，倒數第二 H2）；相關指南 2 條 1:1（170-171 行）。

### 4. 自包含 ✅

- 7 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link binary_option.md、Adapters integrations/betfair.md、相關指南 2 條（accounting、data/）全部存在；檔頭 glossary/README 相對路徑解析；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 35/35 列：欄位名、Rust/Python 型別、必填/預設與 EN 逐列對應；`selection_handicap`「讓分市場的讓分值」＝EN "Handicap value for handicap markets"；`currency`「計價貨幣（quote currency）與結算貨幣」＝EN "Quote and settlement currency"。
- 行為 4 bullet＝EN 53-56（`Alternative`/`SportsBetting`、每 selection 獨立建模、tick scheme 定義賠率級距、保證金預設一）。
- 實例列舉「Betfair 的賽果賠率投注與讓分市場投注」＝EN 7；範例數值經 code 逐位元組比對覆核（`1-123456789-50214.BETFAIR`/`6423`/`12_282_733`/`50214`/`dec!(1)`）。
- 譯註 1/2 屬實（層級術語與 InstrumentId 構成、賠率語義與 tick scheme）。

### 6. Signal/Noise ✅

- High Signal 充分：selection=instrument 的建模語義、賠率價格語義（min/max price 對應賠率區間、tick scheme 定義檔位）、層級術語對照（譯註 1）——皆為建模所需。
- Low Noise：表格機械保留、code 逐字鏡像；導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（表格欄寬） | 36、37 | 欄位表 2 單格溢出（程式量測）：36 行 col4「投注選項（selection）或參賽方（runner）識別碼。」顯示寬 47>44（分隔線 44）；37 行同欄 45>44。Markdown 渲染不受影響，純排版——與 crypto-perpetual 報告 🟡-1 同類（該頁已修，本頁殘留）。 |

### 改善建議

1. （🟡 應修，可交格式工單）欄位表 col4 加寬至 ≥47 並統一 padding——機械可做、不涉文字變更；建議與同類殘留頁（synthetic-instrument）同批處理。

### 結論

六維全數通過（內容面精準乾淨）；無 🔴、1 🟡（表格欄寬 2 單格溢出——cosmetic）、0 🟢。對齊宣稱三方機械驗證成立；欄位表序列 35/35 一致；code block 2/2 逐位元組相同；費率/BitMEX 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 家族四項全 PASS（含單 adapter 敘述句譯形）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
