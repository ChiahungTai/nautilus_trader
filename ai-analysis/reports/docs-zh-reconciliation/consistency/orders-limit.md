# consistency 六維單檔檢查：concepts/orders/limit.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/orders/limit.md` | **評分**: 95/100

檢查基準：全文完整讀取（88 行，非 diff）；對照 EN 原文 `docs/concepts/orders/limit.md`（76 行）；EN drift 形態以 `git diff a878206761..55c0e82053`（+7/−7，與 wave-plan 底冊一致）逐 hunk 核對；W1 orders 批 receipt（`receipts/w1-orders.md`）limit 列（A=2／C=1）獨立複核；code block 逐位元組 diff；殘留掃描 rg 機械執行；orders 家族 12 頁對照。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `c703f5712bb6e330806b4c10da360b0398cc0fb8`：`git hash-object docs/concepts/orders/limit.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）——Python 8 行 v2 頂層 import 逐序同 EN。
- 殘留掃描：U+2011/NBSP/零寬/`以下範例` 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 8 條站內＋1 條對外）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt limit 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | use-cases rewrap＋remain→stay unfilled | PASS | ZH 18「但可能一直未成交（fill），或只部分成交（fill）」＝EN 12-13 "may stay unfilled or fill only partially"；blockquote（20 行）逐字同步 EN 句（含 stay unfilled） |
| A | Related guides `../execution.md`→`../execution/`（zh 無感） | PASS | ZH 81 行 `execution/index.md` 全路徑＝EN `../execution/` 同目標（提前常態化） |
| C | 範例引言重寫 `**範例**：` 句式 | PASS | ZH 24「在 Binance Futures 加密交易所建立…SELL（賣出）20 口 ETHUSDT-PERP 永續合約。設定 **5000 USDT** 的限價，以扮演造市（market making）角色。」——5000 無千分逗號逐字對齊 EN 18 `5000 USDT`（receipt 點名舊譯 5,000 已對齊）；尾句號非冒號；market maker 子句獨立成句＝EN 18 "to act as a market maker" |

### 1. 自洽性 ✅

- 「限價委託（limit order）」全頁譯名單一（8、14、18、24 行等），glossary.md:194 詞對（限價委託，corpus 既有）。
- 導讀（8 行）「只部分成交（fill）」預告與使用情境（18 行）「一直未成交…或只部分成交」呼應，無變體；造市（market making）、post-only、部位（position）用法與 orders/index.md 同場。
- EN 引句 blockquote（20 行）＝corpus 裝置（47 頁 59 處），記錄關鍵句對照。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：導讀「它保證『不會成交（fill）得比限價差』」vs 正文「只在該價格或更佳的價格執行」——同一語義的口語／精確兩表述，EN 導讀層為 zh 自有層（導讀），非矛盾。
- 跨頁：與 market.md（無價格保護對比組）互引語義對稱——limit「不劣於限價但可能不成交」vs market「立即成交但無價格保護」，兩頁各忠實其 EN。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro（FIX 行＋正文，12-14）→ Use cases→使用情境（18）→ Example→範例（24，含 code、詳見）→ Related guides→相關指南（77）。
- ZH 增設節位置與 orders 家族模板一致：導讀（6）、譯註（83，倒數第二 H2）；相關指南 3 條 1:1（79-81 行）。

### 4. 自包含 ✅

- 8 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link market.md/emulated.md、相關指南 3 條（orders/index、emulated、execution/index）全部存在；檔頭 glossary/README 相對路徑解析。
- 對外 URL 1 條（75 行 `LimitOrder` API 參考）——EN 站內絕對路徑既定改寫慣例，譯註 3 明載（corpus 慣例）；code block 自包含。

### 5. 精準度 ✅

- FIX 規格行「`FIX OrdType <40>=2`」逐字保留（12 行）。
- 使用情境三要素（控制執行價格／提供流動性；造市、分批進出、post-only maker 費率；不劣於限價但可能不成交）＝EN 10-13。
- 範例數值經 code 逐位元組比對覆核（`ETHUSDT-PERP.BINANCE`/`20`/`"5000.00"`/`"5_000.00"`）；譯註 1 對 `Price::from("5000.00")` vs `Price.from_str("5_000.00")` 的字串寫法差異解說屬實且與 price increment 精度說法相容。

### 6. Signal/Noise ✅

- High Signal 充分：限價單的核心保證與代價（不劣於限價／可能不成交）、post-only 與 maker 費率的搭配動機、Rust vs Python 參數面差異（譯註 2，`display_qty` 等 Rust-only 參數）。
- Low Noise：導讀/譯註無重複堆疊；blockquote 單句不冗餘。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準（譯註覆蓋） | 87 | 譯註「同 bar.md 慣例」指稱 URL 改寫先例——corpus 慣例宣稱屬實（多頁同款），僅檔名指稱較寬鬆，非缺陷。 |

### 改善建議

1. （🟢 免動）無需修復項。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS（5000 USDT 無千分逗號逐字對齊）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
