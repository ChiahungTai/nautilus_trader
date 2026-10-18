# consistency 六維單檔檢查：concepts/orders/limit_if_touched.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/orders/limit_if_touched.md` | **評分**: 90/100

檢查基準：全文完整讀取（94 行，非 diff）；對照 EN 原文 `docs/concepts/orders/limit_if_touched.md`（84 行）；EN drift 形態以 `git diff a878206761..55c0e82053`（+10/−10，與 wave-plan 底冊一致）逐 hunk 核對；W1 orders 批 receipt limit_if_touched 列（A=3／C=1）獨立複核；code block 逐位元組 diff（含 `DurationNanos` import 變更）；殘留掃描 rg 機械執行；譯註詞況宣稱對 glossary.md 取證。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `84840f6aab36ce301461d9e664011853f4ff92ac`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）——Rust 區塊含 `use nautilus_core::DurationNanos;`＋`DurationNanos::from_mins(60)`（27、35 行）；Python 區塊維持奈秒整數 `3_600_000_000_000`（75 行）＝EN 69 現行形（receipt「EN Python 區塊未改」宣稱屬實）。
- 殘留掃描：U+2011/NBSP/零寬/`3_600_000_000_000_u64`/`以下範例` 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 7 條站內＋1 條對外）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt limit_if_touched 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | U+2011→ASCII（zh 無感）；use-cases rewrap（語義不變） | PASS | 掃描 0 命中 U+2011；ZH 20 使用情境三句結構＝EN 10-12（觸發後生效→停利限價範例→stop-limit 對照） |
| A | Rust code 逐字同步：`DurationNanos` import＋`from_mins(60)`；Python 保持奈秒 | PASS | code diff identical（上節）；`DurationNanos::from_mins(60)`（35 行）與 stop_limit.md:34 同款（家族兩頁同步落地） |
| C | 範例引言重寫為並列式 | PASS | ZH 24「設定限價 30,100 USDT、觸發價 30,150 USDT。該委託（order）於建立一小時後到期。」——兩價格 30,100/30,150 千分逗號逐字對齊 EN 17；到期句＝EN 18 "expires one hour after creation"；尾句號非冒號 |

### 1. 自洽性 ✅（譯註詞況過時除外）

- 「觸價（touch price）限價委託（limit-if-touched order）」全頁譯名單一（1、8、14、20、24 行）；與 market_if_touched.md「觸價（touch price）市價委託（market-if-touched order）」构成 MIT/LIT 家族譯名系統（glossary.md:197 詞對）。
- 「釋出（release）」（8、14、20 行）與 orders 家族 emulation 語境一致；「停損限價委託（stop-limit order）」（20 行）與 stop_limit.md 譯名一致。
- 正文（14 行）與 EN 引句 blockquote（16 行）同語；導讀對「觸發後市場穿越限價時可能無法成交」的預告與使用情境（20 行）「與停損限價委託（stop-limit order）一樣」對照一致。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：導讀「兼具觸發條件與限價保護」vs 使用情境「可能無法成交（fill）」——保護（價格上限）與成交保證是兩件事，EN 10-12 同構（price-protected vs may not fill），非矛盾。
- 跨頁：與 stop_limit.md 的「跳空穿越觸發價與限價可能不成交」語義同構（EN 兩頁共用 "may not fill if the market moves through the limit" 家族句），譯文各自忠實、無抄鄰頁變體。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro（FIX 行＋正文，12-16）→ Use cases→使用情境（20）→ Example→範例（24，含 code、詳見）→ Related guides→相關指南（84）。
- ZH 增設節位置與 orders 家族模板一致：導讀（6）、譯註（90，倒數第二 H2）；相關指南 3 條 1:1（86-88 行，含 `#trigger-type` 錨點＝EN 82）。

### 4. 自包含 ✅

- 7 條站內連結程式全驗（corpus link_check 1986/1986）：`orders/index.md#trigger-type` 錨點存在於 EN 目標頁標題集；emulated.md、execution/index.md 存在；檔頭 glossary/README 解析。
- 對外 URL 1 條（82 行 `LimitIfTouchedOrder` API 參考）——corpus 既定改寫慣例，譯註 1 明載；code block 自包含。

### 5. 精準度 ✅（譯註詞況過時除外）

- FIX 規格行「`FIX OrdType <40>` no dedicated value (commonly `4` Stop Limit with a favorable trigger)」逐字保留（12 行）；譯註 2 的「MIT/LIT 家族無專屬 OrdType、以停損限價搭配有利方向觸發」解說與規格行相符。
- 使用情境「讓帶價格保護的委託（order）只在觸發條件被觸及後才生效——例如在價格接近目標時才掛出停利（take-profit）限價委託（limit order），而不是提早就讓它成為掛單（resting order）」＝EN 10-11（activate…instead of resting it early）；「掛單（resting order）」B 詞括注在場。
- 範例數值經 code 逐位元組比對覆核（`BTCUSDT-PERP.BINANCE`/`5`/`"30100"`/`"30150"`/`Gtd`）。
- **譯註 3 詞況宣稱與 glossary 現狀不符**（見 🟡）。

### 6. Signal/Noise ✅（譯註詞況過時除外）

- High Signal 充分：觸發方向（有利方向，與停損相反）＋觸發後限價保護的雙層語義、GTD 到期的兩語言表達差異（Rust `DurationNanos::from_mins(60)` vs Python 奈秒整數，code 註解可見）、FIX 無專屬 OrdType 的實務實現。
- Low Noise：譯註 3 前半（詞況）為過時資訊（見 🟡），其餘資訊密度良好。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準（譯註詞況） | 94 | 譯註 3 宣稱「觸價（touch price）限價委託（limit-if-touched order）」「停損限價委託（stop-limit order）」「釋出（release）」為 glossary 未登錄的新譯名、均建議入表——**與 glossary 現狀不符**：glossary.md:197（MIT/LIT 詞對）、:196（stop-limit 詞對）、:201（release 釋出）、:205（touch price 觸價）均已登錄。宣稱誤導讀者以為譯名未定；同款過時宣稱在 market_if_touched.md:87、market_to_limit.md:76、stop_limit.md:91、stop_market.md:87（家族共伴，W1 orders 批觀察項——trailing 兩頁同款已修）。 |
| 🟢 | 自洽（跨頁） | 94（vs 家族 4 頁） | 修復時建議 5 頁同批改寫為「已登錄 glossary（196/197/201/205 行）」句式（比照 trailing_stop_market.md:101 修復形），避免只修單頁再生家族變體。 |

### 改善建議

1. （🟡 應修）譯註 3 詞況段改寫為已登錄現狀（保留 LIT 簡稱與 spec_exec_testing 對照——該段有獨立價值）。
2. （🟢 伴隨）與 market_if_touched/market_to_limit/stop_limit/stop_market 四頁同批處理，統一修復句式。

### 結論

六維全數通過（內容面精準乾淨）；無 🔴、1 🟡（譯註 glossary 詞況宣稱過時——寫入時即不真）、1 🟢（家族共伴修復）。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同（含 DurationNanos 同步）；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate；🟡 修復屬譯註層、零正文風險。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
