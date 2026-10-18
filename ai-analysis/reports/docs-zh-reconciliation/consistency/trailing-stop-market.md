# consistency 六維單檔檢查：concepts/orders/trailing_stop_market.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/orders/trailing_stop_market.md` | **評分**: 93/100

檢查基準：全文完整讀取（101 行，非 diff）；對照 EN 原文 `docs/concepts/orders/trailing_stop_market.md`（92 行）；EN drift 形態以 `git diff a878206761..55c0e82053`（+11/−10，與 wave-plan 底冊一致）逐 hunk 核對；W1 orders 批 receipt trailing_stop_market 列（A=3／B=1）獨立複核；:::info None 語義 admonition 與 trailing_stop_limit.md 程式比對（逐字）；code block 逐位元組 diff；譯註詞況宣稱對 glossary.md 取證；orders 家族 9 頁對照。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `47a42360117f958d5a6a0b6f1374a71a44de878a`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）——Rust 30 行含 `trigger_price (materializes from the offset on the first trail)` 註解；Python 8 行 v2 頂層 import 逐序同 EN。
- :::info admonition（85-87 行）與 trailing_stop_limit.md 同區塊**程式比對逐字相同**（identical=True）——「兩頁必須同語」家族硬約束成立。
- 殘留掃描：U+2011/NBSP/零寬/`以下範例` 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 7 條站內＋1 條對外）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt trailing_stop_market 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | U+2011→ASCII；use-cases remain→stay（zh「保持未成交」無感） | PASS | 掃描 0 命中 U+2011；ZH 20 末句「保持未成交（fill）」＝EN 12 "stay unfilled" |
| A | 範例引言僅 lead-in 樣式變更（尾冒號→句號） | PASS | ZH 24 四句事實（Binance Futures／SELL 10 口 ETHUSD-PERP COIN-M 保證金永續／5,000 USD 啟動／距最後成交價 1% 基點偏移追蹤）＝EN 16-18——5,000 千分逗號逐字對齊 EN 18；尾句號非冒號 |
| B | 既有 "If both…" 敘述句改為 `:::info` admonition（語義不變、載體變更） | PASS | ZH 85-87 落點＝code 區塊後、「詳見」（89 行）之前＝EN 79-86 版序；譯文與 trailing_stop_limit.md:86 程式比對逐字相同（家族同語）；「物化（materialize）」B 詞括注在場（glossary.md:278） |
| 附帶 | 譯註引文同步新句式 | PASS | 譯註 3（101 行）引用句「第一次更新時，其觸發價會由 `trailing_offset` 物化（materialize）」與 admonition 內文同語 |

### 1. 自洽性 ✅

- 「追蹤停損市價委託（trailing-stop-market order）」全頁譯名單一（1、8、14、20、24 行）；與 trailing_stop_limit.md「追蹤停損限價委託（trailing-stop-limit order）」构成追蹤家族（glossary.md:198 詞對）、與 stop_market.md 譯名系統銜接。
- 「追蹤偏移（trailing offset）」（8、24、101 行）glossary.md:202 詞對；「基點（basis point）」（8、24 行）glossary.md:204；「釋出（release）」（8、14、20 行）glossary.md:201——B 詞全數括注且家族一致。
- 導讀（8 行）對觸發機制的預告與正文（14 行）、使用情境（20 行）三處同語；「與指定市場價格保持固定偏移」表述兩處一致。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：導讀「讓停損觸發價…保持固定偏移」vs 範例「以距當前最後成交（fill）價…追蹤」——EN 同構（specified market price 泛稱 vs 範例具體 TriggerType::LastPrice 語境），非矛盾。
- 跨頁 trailing_stop_limit.md：兩頁 :::info 逐字同語（家族約束）、使用情境各自表述（市價釋出的滑價風險 vs 限價釋出的不成交風險）——零矛盾、零抄寫。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro（FIX 行＋正文＋blockquote，12-16）→ Use cases→使用情境（20）→ Example→範例（24，含 code、:::info、詳見）→ Related guides→相關指南（91）。
- :::info 落點＝code 區塊後、「詳見」之前＝EN 版序；詳見句（89 行）＝EN 84-86 位置。
- ZH 增設節位置與 orders 家族模板一致：導讀（6）、譯註（97，倒數第二 H2）；相關指南 3 條 1:1（93-95 行，含 `#trailing-offset-type` 錨點＝EN 90）。

### 4. 自包含 ✅

- 7 條站內連結程式全驗（corpus link_check 1986/1986）：`orders/index.md#trailing-offset-type` 錨點存在於 EN 目標頁標題集；emulated.md、execution/index.md 存在；檔頭 glossary/README 解析。
- 對外 URL 1 條（89 行 API 參考）——corpus 改寫慣例，譯註 1 明載；code block 自包含。

### 5. 精準度 ✅

- FIX 規格行「`FIX OrdType <40>=3` (Stop) + trailing peg」逐字保留（12 行）；譯註 2 的 FIX 無追蹤停損專屬 OrdType 解說與規格行相符。
- 使用情境三要素（保護獲利讓部位延續／偏移太緊日常波動觸發、太寬回吐獲利／急遽反轉市價單滑價駁回未成交）＝EN 10-12。
- 範例數值經 code 逐位元組比對覆核（`ETHUSD-PERP.BINANCE`/`10`/`Decimal::from(100)`/`BasisPoints`/`"5000"`/`"5_000"`/`TRAILING_STOP-1` tags）；「COIN-M 保證金」＝EN "COIN_M margined"。
- 譯註 3 詞況宣稱**已修正為現狀**（「均已成登錄於 glossary B 表的譯名」）——與 glossary.md:198/201/202/203/204 相符（W1 補漏批「trailing 譯註 ×2」修復落地，本頁為修復後形）。

### 6. Signal/Noise ✅

- High Signal 充分：None API 語義（兩參數省略→立即啟動＋觸發價物化）、偏移鬆緊取捨、基點偏移的表達方式、Rust 註解與 admonition 的物化互證。
- Low Noise：譯註無過時資訊（詞況已修正）；資訊密度良好。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | Signal/Noise | 101 | 譯註 3「在 corpus execution.md（`MISSING_TRAILING_OFFSET` 等列）已有裸用先例」——指稱 corpus 慣例屬實（execution 頁該詞裸用），僅檔名寬鬆指稱（實為 execution/index.md），同 funding_rate_update 報告登記的家族性 🟢 慣例。 |

### 改善建議

1. （🟢 可選）譯註 3「execution.md」改為 `execution/index.md` 以利讀者定位（家族性一併處理）。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同；:::info None 語義 admonition 與 trailing_stop_limit 逐字同語（家族硬約束 PASS，程式比對）；譯註詞況已為修復後現狀（與 trailing-stop-limit.md 報告時點相比已改善）；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 四項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
