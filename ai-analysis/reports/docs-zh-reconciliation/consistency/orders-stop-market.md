# consistency 六維單檔檢查：concepts/orders/stop_market.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/orders/stop_market.md` | **評分**: 90/100

檢查基準：全文完整讀取（91 行，非 diff）；對照 EN 原文 `docs/concepts/orders/stop_market.md`（79 行）；EN drift 形態以 `git diff a878206761..55c0e82053`（+11/−10，與 wave-plan 底冊一致）逐 hunk 核對；W1 orders 批 receipt stop_market 列（A=2／C=2）獨立複核——使用情境兩段化＋`**not a guaranteed fill price**` 粗體逐句對照；code block 逐位元組 diff；譯註詞況宣稱對 glossary.md 取證（含 denied/rejected 區分條目）。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `7335414a0023f1721e0068c86faa1b138fe78522`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011/NBSP/零寬全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 8 條站內＋1 條對外）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt stop_market 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | U+2011→ASCII；execution link 無感 | PASS | 掃描 0 命中 U+2011；83 行 `execution/index.md` 全路徑＝EN `../execution/` 同目標 |
| C-1 | 使用情境重組：兩段化＋`**not a guaranteed fill price**` 粗體＋句子分割 | PASS | ZH 18/20 兩段切點＝EN 10-11／13-15；「觸發價**不是保證的成交（fill）價格**」（20 行）粗體同步 EN 13；末句「停損限價委託（stop-limit order）則改為提供價格保護，但可能不成交（fill）」＝EN 14-15 對比句；blockquote（22 行）逐字同步（含粗體與 stay unfilled） |
| C-2 | 範例引言重寫（與 market_if_touched 尾句對稱） | PASS | ZH 26「設定觸發價 100,000 USDT，並讓委託（order）在另行通知前持續有效。」——100,000 千分逗號逐字對齊 EN 20；尾句與 market_if_touched.md:24 同款對稱形（receipt 點名）；尾句號非冒號 |

### 1. 自洽性 ✅（譯註詞況過時除外）

- 「停損市價委託（stop-market order）」全頁譯名單一（1、8、14、18、26 行）；與 stop_limit.md 构成停損家族（glossary.md:196）、與 trailing_stop_market.md「追蹤停損市價委託（trailing-stop-market order）」譯名系統銜接。
- 正文（14 行）「針對多頭（LONG）部位（position）的 SELL 委託（order），或針對空頭（SHORT）部位（position）的 BUY 委託（order）」與導讀（8 行）同語；與 market_if_touched.md:14 停利單方向句（LONG 賣／SHORT 買）恰成鏡像——EN 兩頁刻意對稱，譯文保持。
- 「駁回」（20、22 行）＝venue 端否決；譯註 3 對「駁回（rejected）／拒絕（denied）」的區分宣稱與 glossary.md:280-281 相符。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：「本身不進入撮合」（導讀 8 行，zh 自有層）vs 正文「會在觸發價被觸及時釋出（release）市價委託（market order）」——釋出後才進撮合，兩句相容且為 EN 行為的準確概述。
- 跨頁：與 stop_limit.md 的互相對比句（兩頁各在 use-cases 提對方）對稱同語；與 market.md「沒有價格保護」粗體家族形一致（兩頁粗體句均落地、非本頁獨有偏差）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro（FIX 行＋正文，12-14）→ Use cases→使用情境（18-22）→ Example→範例（26，含 code、詳見）→ Related guides→相關指南（79）。
- ZH 增設節位置與 orders 家族模板一致：導讀（6）、譯註（85，倒數第二 H2）；相關指南 3 條 1:1（81-83 行，含 `#trigger-type` 錨點）。

### 4. 自包含 ✅

- 8 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link stop_limit.md／orders/index.md#trigger-type 錨點存在；emulated.md、execution/index.md 存在；檔頭 glossary/README 解析。
- 對外 URL 1 條（77 行 API 參考）——corpus 改寫慣例，譯註 4 明載；code block 自包含。

### 5. 精準度 ✅（譯註詞況過時除外）

- FIX 規格行「`FIX OrdType <40>=3` (Stop)」逐字保留（12 行）。
- 使用情境「快速或跳空的市場可能產生可觀的滑價。釋出（release）的委託（order）仍可能被駁回，或在沒有可交易市場時維持未成交（fill）」＝EN 13-14（substantial slippage／rejected／stay unfilled when no market is available）——否定詞、條件、後果鏈完整。
- 範例數值經 code 逐位元組比對覆核（`BTCUSDT.BINANCE`/`1`/`"100000"`/`Price.from_int(100_000)`）；譯註 2「在另行通知前持續有效＝GTC 語意」與 code `TimeInForce.Gtc`（預設值註解）互證。
- **譯註 1 詞況宣稱與 glossary 現狀不符**（見 🟡）。

### 6. Signal/Noise ✅（譯註詞況過時除外）

- High Signal 充分：停損方向語義（LONG 賣／SHORT 買）、觸發價≠成交價的三重殘餘風險（滑價／駁回／無市場）、與停損限價的取捨、駁回/拒絕詞義區分（譯註 3）。
- Low Noise：譯註 1（詞況）為過時資訊（見 🟡），其餘資訊密度良好。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準（譯註詞況） | 87 | 譯註 1 宣稱「停損市價委託（stop-market order）」為本頁起用的複合譯名、glossary 目前僅登錄通稱「停損單（stop order）」、此複合詞已列入 glossary 建議——**與 glossary 現狀不符**：glossary.md:196 已登錄。同款過時宣稱家族共伴（limit_if_touched.md:94、market_if_touched.md:87、market_to_limit.md:76、stop_limit.md:91）。 |
| 🟢 | 自洽（跨頁） | 87（vs 家族 4 頁） | 修復時 5 頁同批處理，統一為「已登錄 glossary（196 行）」句式。 |

### 改善建議

1. （🟡 應修）譯註 1 詞況段改寫為已登錄現狀。
2. （🟢 伴隨）與家族 4 頁同批處理。

### 結論

六維全數通過（內容面精準乾淨）；無 🔴、1 🟡（譯註 glossary 詞況宣稱過時——寫入時即不真）、1 🟢（家族共伴修復）。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同；`**不是保證的成交（fill）價格**` 粗體與兩段化重組完整落地；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate；🟡 修復屬譯註層、零正文風險。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
