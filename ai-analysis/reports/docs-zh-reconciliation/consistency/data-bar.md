# consistency 六維單檔檢查：data/bar.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/data/bar.md`（91 行）| **評分**: 97/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/data/bar.md`（working tree 版，經 hash 驗證 = pin `55c0e82053` blob）。依 receipt `receipts/w1-data.md`（本頁 A=1／B=1：volume 欄位語彙對齊＋warning admonition 新增）。corpus gate 證據：`link_check` exit=0（1986 links all resolve）、`term_gate` exit=0（336 strict B-pairs, 0 bare occurrences），2026-10-18。

### 1. 自洽性 ✅

- 檔頭（`bar.md:3`）宣稱 `最後對齊 55c0e82053`＋`EN blob: c2715c6ea898d674fc2d145f5e0a0f1373989732`——機械驗證：`git rev-parse 55c0e82053:docs/concepts/data/bar.md` 與 `git hash-object docs/concepts/data/bar.md` 兩者皆 `c2715c6e…`，逐字吻合（freshness 準確）。
- 導讀（`bar.md:8`）宣稱「bar 可由 venue 端 adapter 外部提供，也可由 NautilusTrader 從 quote tick、trade tick 或更小的 bar 聚合」與正文（`bar.md:12`）及 EN 原文（`bar.md:3-4`）三方一致。
- 譯註「內部／外部 bar 對應 `BarType` 字串最後一段規格」（`bar.md:90`）與行為節「`bar_type` 決定 bar 是內部（internal）或外部（external）」（`bar.md:33`）互洽，且範例字串 `AUD/USD.SIM-1-MINUTE-LAST-EXTERNAL`（`bar.md:51`、`69`）實際展示該規格——宣稱與示例互相印證。

### 2. 矛盾性 ✅

- 全頁無互相矛盾陳述。行為節四條（`bar.md:31-34`）與 EN `bar.md:21-24` 逐條對應，條件詞（必須大於或等於／小於或等於）方向無反轉。
- warning admonition（`bar.md:36-39`）「`ts_init` 必須代表 bar 區間的收盤」與 EN `bar.md:26-30` 語義一致；與 bar-execution.md 的 bar timestamp convention 主題句（ZH 譯文）同源（w1-data receipt 明載沿用其句式）。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro → Fields → Behavior（含 admonition）→ Example（Rust→Python）→ Related guides。ZH 模板增補節（導讀置頂 `bar.md:6`、譯註置尾 `bar.md:86`）位置與 data/ 群 sibling 頁一致。
- 欄位表 8 列順序與 EN 完全相同（bar_type→open→high→low→close→volume→ts_event→ts_init）。

### 4. 自包含 ✅

- 全部引用機械驗證存在：正文/相關指南/譯註連結 `quote_tick.md`、`trade_tick.md`、`data/index.md`（3 處 anchor：`#bars-and-aggregation`=EN `index.md:74` H2、`#bar-types`=EN `index.md:161` H3、`#defining-bar-types-with-string-syntax`=EN `index.md:204` H3）、`backtesting/bar-execution.md#bar-timestamp-convention`=EN `bar-execution.md:10` H2——全數命中；檔頭 glossary/README 連結由 link_check 覆蓋（corpus 全綠）。
- 譯註首條（`bar.md:88`）宣稱 API 參考站 URL 改寫（`/docs/...`→`https://nautilustrader.io/docs/...`）——與 EN `bar.md:75` 的站內路徑對照屬實，且為 corpus 慣例（同 execution.md／strategies.md）。

### 5. 精準度 ✅

- 欄位表逐欄對照 EN 吻合：8 列型別（`Price`×4、`Quantity`、`UnixNanos`/`int`×2）與 Required 逐字；`volume` 列「成交量（或以 tick 數作為成交量代理）」= EN `Traded volume or tick-volume proxy`（w1-data F1 裁定詞形）。
- Rust／Python 範例與 EN 逐字一致（`0.65000`/`0.65010`/`0.64990`/`0.65005`/`1000000`、`1_000_000_000`/`1_000_000_100`、`Quantity.from_int`）。
- 無 `nautilus_trader.model.enums`／`.data` 深層 import 殘留（rg 驗證 0 命中）、無 U+2011 連字號。

### 6. Signal/Noise ✅

- 譯註四條各承載非顯而易見知識：URL 改寫慣例（`:88`）、v2 頂層 import 狀態（`:89`）、內部/外部 bar 與 `@` 語法指引（`:90`）、`ts_event`/`ts_init` 語意與源碼出處（`:91`——`HasTsInit` 文檔註解位置）。導讀給出本頁在 data/ 群的定位與互補頁分流。
- EN 引塊 1 處（`bar.md:14`）屬 docs-zh 模板慣例；無裸 URL（API 參考 URL 為正文合法外連）、無 `@` transclusion。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自包含 | 84 | `https://nautilustrader.io/docs/python-api-latest/model/data.html` 為外部 URL，機械上無法驗證目標存活；全 corpus 同款改寫（譯註已宣告），風險共同承擔、非本頁缺陷。 |

### 改善建議
1. （🟢 追蹤）外部 API 參考 URL 的存活屬 corpus 級議題，建議 Final 波次抽樣人工點檢一次即可。

### 結論
六維全部通過，無 🔴／🟡。W1 批次兩項變更（volume 語彙、warning admonition）落地正確；檔頭 blob 逐字吻合；全部 anchor 實存；範例數值逐字一致。可過 gate。
