# consistency 六維單檔檢查：concepts/orders/market_to_limit.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/orders/market_to_limit.md` | **評分**: 90/100

檢查基準：全文完整讀取（78 行，非 diff）；對照 EN 原文 `docs/concepts/orders/market_to_limit.md`（67 行）；EN drift 形態以 `git diff a878206761..55c0e82053`（+5/−5，與 wave-plan 底冊一致）逐 hunk 核對——本頁為 W1 orders 批唯一全 A 頁（receipt A=3、零 C）；code block 逐位元組 diff（含 blockquote U+2011 同步核對）；譯註詞況宣稱對 glossary.md 取證。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `72c5d343706ead6fa97890970151930d16712cfa`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011/NBSP/零寬全 0 命中（blockquote 引句內連字號已同步 ASCII——receipt 點名項落地）。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 7 條站內＋2 條對外）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt market_to_limit 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | U+2011→ASCII ×2（正文無感；blockquote 引句同步） | PASS | 掃描 0 命中 U+2011；blockquote（20 行）引句 "Use a *Market-To-Limit* order to take liquidity at the best available price without sweeping deeper levels." 為 ASCII 連字號＝EN 現行 |
| A | use-cases rewrap（無感）；execution link 無感 | PASS | ZH 18 三句結構＝EN 10-12；72 行 `execution/index.md` 全路徑＝EN `../execution/` 同目標 |
| A | 範例引言僅 lead-in 樣式變更（`**範例**：`＋尾冒號→句號） | PASS | ZH 24「在 Interactive Brokers 的 [IdealPro](https://ibkr.info/node/1708) Forex ECN 上，建立以 JPY 買進（BUY）200,000 USD 的市價轉限價委託（market-to-limit order）。」——事實零變更（200,000 千分逗號逐字對齊 EN 17）；尾句號非冒號 |

### 1. 自洽性 ✅（譯註詞況過時除外）

- 「市價轉限價委託（market-to-limit order）」全頁譯名單一（1、8、14、18、24 行）；與 market.md／limit.md「兩個組成階段各自的型別頁」（導讀 8 行）构成家族系統；glossary.md:196 詞對（stop-market／stop-limit／market-to-limit 同列）。
- 正文（14 行）「首次成交（fill）後，任何未成交（fill）數量會以該成交（fill）價格掛為限價委託（limit order）」與導讀、使用情境（18 行）「剩餘數量可能維持未成交（fill）」三處同語。
- EN 引句 blockquote（20 行）＝corpus 裝置，記錄使用情境首句對照。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：正文「以市價委託（market order）送出」vs 使用情境「不一路掃過更深的檔位」——兩段式行為（先市價後限價）的兩面表述，EN 5-6／10-12 同構，非矛盾。
- 跨頁：與 market.md 的無保護語義無混淆——本頁首次成交後轉限價即獲得價格約束，EN 未做此對比、譯文未越界添加。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro（FIX 行＋正文，12-14）→ Use cases→使用情境（18）→ Example→範例（24，含 code、詳見）→ Related guides→相關指南（69）。
- ZH 增設節位置與 orders 家族模板一致：導讀（6）、譯註（74，倒數第二 H2）；相關指南 2 條 1:1（71-72 行＝EN 66-67）。

### 4. 自包含 ✅

- 7 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link market.md／limit.md、相關指南 2 條存在；檔頭 glossary/README 解析。
- 對外 URL 2 條：`https://ibkr.info/node/1708`（26 行，EN 原文既有）＋API 參考（67 行，corpus 改寫慣例——譯註 2 明載）；code block 自包含。

### 5. 精準度 ✅（譯註詞況過時除外）

- FIX 規格行「`FIX OrdType <40>=K` (Market With Left Over as Limit)」逐字保留（12 行）；譯註 1 的正式名稱解說（剩餘量轉限價的市價單、兩段式行為）與規格行相符。
- 使用情境「適合薄弱的 order book，或限制進一步市場衝擊很重要的大額委託（order）」＝EN 11 "thin books or larger orders where limiting further market impact matters"。
- 範例數值經 code 逐位元組比對覆核（`USD/JPY.IDEALPRO`/`200_000`/`Gtc`）。
- **譯註 1 詞況宣稱與 glossary 現狀不符**（見 🟡）。

### 6. Signal/Noise ✅（譯註詞況過時除外）

- High Signal 充分：兩段式行為（市價→首成交價掛限價）、適用場景（薄 book／限市場衝擊）、殘餘風險（市場離開首成交價則剩餘量不成交）、FIX K 的正式名稱語義。
- Low Noise：譯註 1 前半（詞況）為過時資訊（見 🟡），其餘資訊密度良好。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準（譯註詞況） | 76 | 譯註 1 宣稱「市價轉限價委託（market-to-limit order）」為本頁起用的複合譯名（glossary 未登錄，已列入建議）——**與 glossary 現狀不符**：glossary.md:196 已登錄該詞對（與 stop-market／stop-limit 同列）。宣稱誤導讀者以為譯名未定；同款過時宣稱家族共伴（limit_if_touched.md:94、market_if_touched.md:87、stop_limit.md:91、stop_market.md:87）。 |
| 🟢 | 自洽（跨頁） | 76（vs 家族 4 頁） | 修復時 5 頁同批處理，統一為「已登錄 glossary」句式。 |

### 改善建議

1. （🟡 應修）譯註 1 詞況段改寫為已登錄現狀（保留 FIX K 正式名稱解說——有獨立價值）。
2. （🟢 伴隨）與家族 4 頁同批處理。

### 結論

六維全數通過（內容面精準乾淨，W1 批唯一零 C 頁）；無 🔴、1 🟡（譯註 glossary 詞況宣稱過時——寫入時即不真）、1 🟢（家族共伴修復）。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同；blockquote 連字號同步落地；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate；🟡 修復屬譯註層、零正文風險。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
