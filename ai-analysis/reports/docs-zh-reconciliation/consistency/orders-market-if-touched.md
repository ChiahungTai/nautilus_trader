# consistency 六維單檔檢查：concepts/orders/market_if_touched.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/orders/market_if_touched.md` | **評分**: 90/100

檢查基準：全文完整讀取（87 行，非 diff）；對照 EN 原文 `docs/concepts/orders/market_if_touched.md`（79 行）；EN drift 形態以 `git diff a878206761..55c0e82053`（+11/−10，與 wave-plan 底冊一致）逐 hunk 核對；W1 orders 批 receipt market_if_touched 列（A=2／C=2）獨立複核——含正文第二句主詞改換（C 類）逐詞對照；code block 逐位元組 diff；譯註詞況宣稱對 glossary.md 取證。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `c77f9a16e73099647cc9016c7539386b9dd7fe66`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011/NBSP/零寬全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 7 條站內＋1 條對外）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt market_if_touched 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | U+2011→ASCII（zh 無感）；use-cases rewrap＋remain→stay | PASS | 掃描 0 命中 U+2011；ZH 20 末句「保持未成交（fill）」＝EN 13-14 "stay unfilled" |
| C-1 | 正文第二句主詞改換：停利單 sells/buys | PASS | ZH 14「停利（take-profit）委託（order）會對多頭（LONG）部位（position）賣出，或對空頭（SHORT）部位（position）買入。」——動詞歸屬停利單＝EN 6-7 "A take-profit order sells against a LONG position or buys against a SHORT position"；LONG/SHORT 括注補齊對齊 stop_market.md:14 成稿形；無舊譯「掛 SELL 委託」靜態描述殘留 |
| C-2 | 範例引言重寫 | PASS | ZH 24「設定觸發價 10,000 USDT，並讓委託（order）在另行通知前持續有效。」——10,000 千分逗號逐字對齊 EN 19；尾句＝EN 19-20 "keep the order active until further notice"；尾句號非冒號 |

### 1. 自洽性 ✅（譯註詞況過時除外）

- 「觸價（touch price）市價委託（market-if-touched order）」全頁譯名單一（1、8、14、20、24 行）；與 limit_if_touched.md 构成 MIT/LIT 家族（glossary.md:197）。
- 正文（14 行）三句（釋出機制→回檔進場/停利→停利單方向）與導讀（8 行）「觸發方向與停損單（stop order）相反：買在當前市場下方、賣在上方」語義一致；「停損單（stop order）」＝glossary 既有通稱。
- 「釋出（release）」（8、14、20 行）家族一致。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：使用情境「觸價（touch price）並不保證成交（fill）價格」未粗體（20 行）vs stop_market「**不是保證的成交（fill）價格**」粗體（20 行）——EN 兩頁即如此（market_if_touched EN 13 無粗體、stop_market EN 13 有粗體），譯文各忠實其源、非遺漏。
- 跨頁：與 stop_market.md 的「另行通知前持續有效」尾句對稱形（receipt 點名）落地一致（兩頁 24/26 行同款句式）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro（FIX 行＋正文，12-16）→ Use cases→使用情境（20）→ Example→範例（24，含 code、詳見）→ Related guides→相關指南（77）。
- ZH 增設節位置與 orders 家族模板一致：導讀（6）、譯註（83，倒數第二 H2）；相關指南 3 條 1:1（79-81 行，含 `#trigger-type` 錨點＝EN 77）。

### 4. 自包含 ✅

- 7 條站內連結程式全驗（corpus link_check 1986/1986）：`orders/index.md#trigger-type` 錨點存在；emulated.md、execution/index.md 存在；檔頭 glossary/README 解析。
- 對外 URL 1 條（75 行 API 參考）——corpus 改寫慣例，譯註 1 明載；code block 自包含。

### 5. 精準度 ✅（譯註詞況過時除外）

- FIX 規格行「`FIX OrdType <40>=J` (Market If Touched)」逐字保留（12 行）。
- 使用情境「觸發方向與停損單（stop order）相反——例如在當前市場下方買入、或在上方賣出」＝EN 11-12 "triggers in the opposite market direction from a stop order, such as buying below or selling above"；「釋出的市價委託仍可能滑價、被駁回（rejected）或保持未成交」＝EN 13-14。
- 範例數值經 code 逐位元組比對覆核（`ETHUSDT-PERP.BINANCE`/`10`/`"10000.00"`/`"10_000.00"`）。
- **譯註 3 詞況宣稱與 glossary 現狀不符**（見 🟡）。

### 6. Signal/Noise ✅（譯註詞況過時除外）

- High Signal 充分：MIT 觸發方向與停損相反的判準（買下/賣上）、停利單的方向語義（LONG 賣／SHORT 買）、觸價不等於成交價的殘餘風險。
- Low Noise：譯註 3 前半（詞況）為過時資訊（見 🟡），其餘資訊密度良好。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準（譯註詞況） | 87 | 譯註 3 宣稱「觸價（touch price）市價委託（market-if-touched order）」為 glossary 未登錄新譯名、「觸價（touch price）」「釋出（release）」同為新詞均建議入表——**與 glossary 現狀不符**：glossary.md:197（MIT/LIT）、:205（touch price）、:201（release）均已登錄。同款過時宣稱家族共伴（limit_if_touched.md:94、market_to_limit.md:76、stop_limit.md:91、stop_market.md:87）。 |
| 🟢 | 自洽（跨頁） | 87（vs 家族 4 頁） | 修復時 5 頁同批處理，統一為「已登錄 glossary」句式（比照 trailing_stop_market.md:101 修復形）。 |

### 改善建議

1. （🟡 應修）譯註 3 詞況段改寫為已登錄現狀（保留 MIT 簡稱對照——有獨立價值）。
2. （🟢 伴隨）與家族 4 頁同批處理。

### 結論

六維全數通過（內容面精準乾淨——主詞改換與方向語義逐詞對齊）；無 🔴、1 🟡（譯註 glossary 詞況宣稱過時——寫入時即不真）、1 🟢（家族共伴修復）。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate；🟡 修復屬譯註層、零正文風險。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
