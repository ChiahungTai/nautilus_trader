# consistency 六維單檔檢查：concepts/orders/market.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/orders/market.md` | **評分**: 95/100

檢查基準：全文完整讀取（78 行，非 diff）；對照 EN 原文 `docs/concepts/orders/market.md`（66 行）；EN drift 形態以 `git diff a878206761..55c0e82053`（+9/−8，與 wave-plan 底冊一致）逐 hunk 核對；W1 orders 批 receipt market 列（A=3／C=1）獨立複核——C 類使用情境整節重組（兩段化＋`**no price protection**` 粗體）逐句對照；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `8be8a33f2cdc0193dd246084728a39ca8983373a`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011/NBSP/零寬/`reduce‑only`（U+2011 形）全 0 命中（`reduce-only` ASCII 形在場＝EN 現行）。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 7 條站內＋2 條對外）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt market 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | `reduce‑only`→`reduce-only`（zh 無感）；execution link 無感 | PASS | 掃描 0 命中 U+2011；72 行 `execution/index.md` 全路徑＝EN `../execution/` 同目標 |
| A | 範例引言僅 lead-in 樣式變更（事實未動） | PASS | ZH 26「在 Interactive Brokers 的 [IdealPro](https://ibkr.info/node/1708) Forex ECN 上，建立以 USD 買進（BUY）100,000 AUD 的市價委託（market order）。」——100,000 千分逗號逐字對齊 EN 19；尾句號非冒號 |
| C | 使用情境整節重組：兩段化＋粗體＋句子分割 | PASS | ZH 18/20 兩段切點＝EN 10-11／13-14（第一段終於「例子包括…」，第二段獨立陳述風險代價）；「**沒有價格保護**」（20 行）粗體同步 EN `**no price protection**`；blockquote（22 行）含粗體逐字同步 |

### 1. 自洽性 ✅

- 「市價委託（market order）」全頁譯名單一（1、8、14、18、20、26 行）；與 limit.md「限價委託（limit order）」构成對比組（導讀 8 行明示互補）。
- 導讀「代價是沒有價格保護：價差成本、滑價與無市場可交易的風險都由下單方承擔」與使用情境第二段（20 行）三要素（價差成本／滑價／無市場駁回或未成交）一致。
- 「駁回」（20 行）＝venue 端否決語境，與 glossary.md:281（rejected 駁回）相符；「維持未成交（fill）」＝stay unfilled 家族形。

### 2. 矛盾性 ✅

- 頁內無矛盾。「venue 仍可能駁回該委託（order）或讓它維持未成交（fill）」的「仍」（20 行）對應 EN "can still"——保留「沒有價格保護下的剩餘風險」語義層次。
- 跨頁：與 limit.md 導讀互引（速度 vs 價格控制）對稱成立；與 stop_market.md「觸發價不是保證的成交價格」同為無保護家族句但語境不同（本頁無觸發），無誤抄。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro（FIX 行＋正文，12-14）→ Use cases→使用情境（18-22）→ Example→範例（26，含 code、詳見）→ Related guides→相關指南（69）。
- ZH 增設節位置與 orders 家族模板一致：導讀（6）、譯註（74，倒數第二 H2）；相關指南 2 條 1:1（71-72 行＝EN 65-66）。

### 4. 自包含 ✅

- 7 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link orders/index.md、execution/index.md 存在；檔頭 glossary/README 解析。
- 對外 URL 2 條：`https://ibkr.info/node/1708`（26 行，EN 原文既有）＋API 參考（67 行，corpus 改寫慣例——譯註 1 明載）；code block 自包含。

### 5. 精準度 ✅

- FIX 規格行「`FIX OrdType <40>=1`」逐字保留（12 行）。
- 正文「指示 venue（交易場所）立即以當時最佳可得價格交易某數量。它也可以攜帶有效時間（time-in-force）與 reduce-only 指示」＝EN 5-6；TIF/reduce-only 在 code 區塊均有對應參數可互證。
- 範例數值經 code 逐位元組比對覆核（`AUD/USD.IDEALPRO`/`100_000`/`Ioc`/`ENTRY` tags）。
- 譯註 2「Rust 走 `self.order()`、Python 走 `self.order_factory`」與兩 code block 首行呼應，屬實。

### 6. Signal/Noise ✅

- High Signal 充分：無價格保護的三具體代價（價差成本／滑價／無市場）、IOC 示範與 ENTRY tags、兩語言下單入口差異（譯註 2）。
- Low Noise：導讀/譯註無重複堆疊；blockquote 單句聚焦風險句。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | Signal/Noise | 78 | 譯註 3（v2 import 宣稱）與 limit.md 等家族頁同款——家族模板慣例，非本頁噪音。 |

### 改善建議

1. （🟢 免動）無需修復項。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同；`**沒有價格保護**` 粗體與兩段化重組完整落地；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
