# consistency 六維單檔檢查：concepts/orders/trailing_stop_limit.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/orders/trailing_stop_limit.md` | **評分**: 90/100

檢查基準：全文完整讀取（106 行，非 diff）；對照 EN 原文 `docs/concepts/orders/trailing_stop_limit.md`（98 行）；EN drift 形態以 `git diff a878206761..55c0e82053`（+12/−7，與 wave-plan 底冊一致）逐 hunk 核對；W1 orders 批 receipt（`receipts/w1-orders.md`）trailing_stop_limit 列（A=2/B=1/C=1）逐項獨立複核；code block 逐位元組 diff；:::info None 語義 admonition 與 trailing_stop_market.md 逐字對照（receipt「兩頁必須同語」硬約束）；殘留掃描 rg 機械執行；譯註宣稱對 glossary.md 取證（含登錄狀態與 git 歷史比對）；orders 家族 9 頁 code block 對照。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `d314cab2cfe695d8659c5026709c9858f6a4c3e6`：`git hash-object docs/concepts/orders/trailing_stop_limit.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）——Rust 24 行含註解對齊、Python 8 行 v2 頂層 import 逐序同 EN。
- 本頁無表格；殘留掃描：U+2011/NBSP/零寬/fee/BitMEX 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 8 條）；`term_gate.py` 330 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt §逐頁處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | 範例引言四句重構 | PASS | ZH 24 行四句結構＝EN 17-19（建立→限價起掛→啟動→偏移追蹤→持續有效）：「在 Currenex FX ECN 建立…以 USD 買入（BUY）1,250,000 AUD。它以 0.71000 USD 的限價起掛，於 0.72000 USD 啟動，之後以距當前 ask 報價 0.00100 USD 的停損偏移追蹤。該委託（order）在另行通知前持續有效。」——數字 1,250,000/0.71000/0.72000/0.00100 逐字核對 EN；`**範例**：` 句式＝corpus 9 頁同款；尾句號非冒號 |
| B | 新增 `:::info` admonition（None API 語義） | PASS | ZH 90-92 行落點＝code 區塊後、「詳見」之前（EN 85-88 版序；receipt 記初稿誤置已自校——現位正確）；譯文「若 `activation_price` 與 `trigger_price` 兩者皆省略，委託（order）會以當前市場價格立即啟動。第一次更新時，其觸發價會由 `trailing_offset` 物化（materialize）出來。」與 trailing_stop_market.md:86 **逐字相同**（程式比對）——receipt「兩頁必須同語」硬約束成立 |
| A | U+2011→ASCII；execution link 無感 | PASS | 掃描 0 命中 U+2011；100 行 `execution/index.md` 全路徑＝EN `../execution/` 同目標 |
| 附帶 | 譯註 GTD 等記述 | PASS | 106 行譯註 3 末句「Python 範例採 v2 頂層 `nautilus_trader.model` import，無 v1 殘留」＝code diff 屬實 |

**家族取證**：

- None 語義 admonition 兩頁同語（上表 B 行）＝orders/index.md「觸發類型／追蹤偏移類型」節 None 表述（index.md:226、242「未指定…時以 `None` 表示」）的同一詞彙場延伸——三點一線（index 總覽→trailing 兩頁）零第二說法。
- Rust 範例註解 `trigger_price (materializes from the offset on the first trail)`（44 行）與 admonition「物化（materialize）」同源互證（receipt trailing_stop_market 附帶項同款宣稱，本頁亦成立）。

### 1. 自洽性 ✅（譯註詞況過時除外）

- 「追蹤停損限價委託（trailing-stop-limit order）」全頁 5 處（1、8、14、20、24 行）單一譯名；與 stop_limit.md「停損限價委託（stop-limit order）」、trailing_stop_market.md「追蹤停損市價委託（trailing-stop-market order）」构成 orders 家族譯名系統（glossary.md:195/197 詞對）。
- 「釋出（release）」（8、14、20 行）與 orders/index.md emulation 語境一致；與「釋放」（資源釋放）無混淆（本頁無資源語境）。
- 導讀（8 行）對兩偏移參數的預告與譯註 3 的 `limit_offset`/`trailing_offset` 分工解說一致；正文 14 行與 EN 5-7 句構對應。
- EN 引句 blockquote（16 行）＝corpus 裝置（47 頁 59 處），記錄首段重譯對照。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：正文「與指定的市場價格保持固定偏移」vs 範例「距當前 ask 報價…追蹤」——EN 同構（specified market price 泛稱 vs 範例具體 TriggerType::BidAsk 語境），非矛盾。
- 跨頁 trailing_stop_market.md：兩頁 :::info 逐字同語（家族約束）、使用情境各自表述（限價 vs 市價釋出）——零矛盾。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro（含 FIX 規格行）→正文（10-16）、Use cases→使用情境（18）、Example→範例（22，含 code、:::info、詳見）、Related guides→相關指南（96）。
- :::info 落點＝code 區塊後、「詳見」之前＝EN 版序；詳見句（94 行）＝EN 90-92 位置。
- ZH 增設節位置與 orders 家族模板一致：導讀（6）、譯註（102，倒數第二 H2）；相關指南 3 條 1:1（98-100 行）。

### 4. 自包含 ✅

- 8 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 2 條——`orders/index.md#trailing-offset-type`（98 行）存在於 EN 目標頁標題集；`emulated.md`（8、99 行）存在。
- 對外 URL 1 條（94 行 API 參考 `https://nautilustrader.io/docs/python-api-latest/model/orders.html#nautilus_trader.model.TrailingStopLimitOrder`）——EN 站內絕對路徑既定改寫慣例，譯註 1 明載（corpus 慣例）；code block 自包含。

### 5. 精準度 ✅（譯註詞況過時除外）

- FIX 規格行「`FIX OrdType <40>=4` (Stop Limit) + trailing peg」逐字保留（12 行）＝譯註 2 宣稱（FIX 無追蹤停損專屬 OrdType，以 Stop Limit＋trailing peg 實現）。
- 使用情境兩要素（動態追蹤保護＋最差成交價）＝EN 11-13；「快速反轉時，釋出（release）的限價委託（limit order）可能無法成交（fill），使部位（position）維持未平倉」限定詞完整。
- 範例數值經 code 逐位元組比對覆核（含 `dec!(0.00050)`/`dec!(0.00100)`/`1_250_000`/`0.71000`/`0.72000`）。
- 譯註 1/2 屬實；**譯註 3 詞況宣稱與 glossary 現狀不符**（見 🟡）。

### 6. Signal/Noise ✅

- High Signal 充分：None API 語義（兩參數省略→立即啟動＋觸發價物化）、`limit_offset` vs `trailing_offset` 兩偏移參數分工（譯註 3）、觸發後限價單可能不成交的風險代價——皆為下單 API 使用者必需。
- Low Noise：譯註 3 前半（詞況）為過時資訊（見 🟡），其餘資訊密度良好。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準（譯註詞況） | 106 | 譯註 3 宣稱「追蹤停損限價委託（trailing-stop-limit order）」「停損限價委託（stop-limit order）」「追蹤偏移（trailing offset）」「釋出（release）」為 glossary 未登錄的新譯名——**與 glossary 現狀不符**：glossary.md:197（trailing-stop-market/limit order 詞對）、:195（stop-limit order 詞對）、:201（trailing offset）、:200（release 釋出）均已登錄，且均早於 W1 批次存在（`git log -S` 追溯：詞對由 commit `986369abda` 2026-08-19 加入，W1 orders 批為 2026-10-18 working tree 編輯）——宣稱在寫入時即為過時。誤導讀者以為譯名未定。同款過時宣稱亦在 trailing_stop_market.md 譯註（家族共伴）。 |
| 🟢 | 自洽（跨頁） | 106（vs trailing_stop_market.md 譯註） | 「均建議入表」收尾語兩頁同款——修復時建議兩頁一併改寫為「已登錄 glossary（195/197/200/201 行）」，避免只修一頁再生家族變體。 |

### 改善建議

1. （🟡 應修）譯註 3 詞況段改寫為已登錄現狀（保留 `limit_offset`/`trailing_offset` 分工解說——該段有獨立價值）；同款修復涵蓋 trailing_stop_market.md 譯註。
2. （🟢 伴隨）上項修復時兩頁同批處理，維持「兩頁同語」家族約束。

### 結論

六維全數通過；內容面（正文/表格無表格/code）精準乾淨，唯一偏差在譯註詞況層。無 🔴、1 🟡（譯註 glossary 詞況宣稱過時——寫入時即不真）、1 🟢（家族共伴修復）。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同；:::info None 語義 admonition 與 trailing_stop_market 逐字同語（家族硬約束 PASS）；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 四項全 PASS。可過 gate；🟡 修復屬譯註層、零正文風險。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
