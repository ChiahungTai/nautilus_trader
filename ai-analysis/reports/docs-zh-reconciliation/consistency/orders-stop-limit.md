# consistency 六維單檔檢查：concepts/orders/stop_limit.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/orders/stop_limit.md` | **評分**: 90/100

檢查基準：全文完整讀取（95 行，非 diff）；對照 EN 原文 `docs/concepts/orders/stop_limit.md`（82 行）；EN drift 形態以 `git diff a878206761..55c0e82053`（+9/−9，與 wave-plan 底冊一致）逐 hunk 核對；W1 orders 批 receipt stop_limit 列（A=3／C=1＋GTD 譯註更新）獨立複核；code block 逐位元組 diff（含 `DurationNanos` 同步）；譯註詞況宣稱對 glossary.md 取證。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `f6910408d796cb59e888f15b9bef0475d1289ce6`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）——Rust 含 `use nautilus_core::DurationNanos;`＋`DurationNanos::from_mins(60)`（27、34 行）；Python 維持奈秒整數 `3_600_000_000_000`（74 行）＝EN 現行。
- 殘留掃描：U+2011/NBSP/零寬/`3_600_000_000_000_u64` 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 8 條站內＋1 條對外）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt stop_limit 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | U+2011→ASCII；use-cases rewrap＋"such as for"→". Examples include" | PASS | 掃描 0 命中 U+2011；ZH 18「例如有價格保護的出場或突破進場」＝EN 10-11 "Examples include price-protected exits or breakout entries" 句式 |
| A | Rust code DurationNanos 同步（同 limit_if_touched） | PASS | code diff identical；`DurationNanos::from_mins(60)` 兩頁同款（家族同步落地） |
| C | 範例引言重寫為並列式 | PASS | ZH 24「設定限價 1.3000 USD、觸發價 1.30010 USD。該委託（order）於建立一小時後到期。」——1.3000（敘述 4 位）與 code `"1.30000"`（5 位）分工逐字對齊 EN 16-17；到期句＝EN 17 |
| 附帶 | 譯註 GTD 記述更新（奈秒→雙語言現行形） | PASS | 譯註 3（93 行）「Rust 端以 `DurationNanos::from_mins(60)` 表示，Python 端仍以奈秒整數 `3_600_000_000_000` 表示」——與兩 code block 現況逐項相符（舊「奈秒」統稱已清除） |

### 1. 自洽性 ✅（譯註詞況過時除外）

- 「停損限價委託（stop-limit order）」全頁譯名單一（1、8、14、18、24 行）；與 stop_market.md「停損市價委託（stop-market order）」构成停損家族（glossary.md:196 詞對）、與 trailing_stop_limit.md 譯名系統銜接。
- 導讀（8 行）「比停損市價委託（stop-market order）多一層價格保護：成交（fill）不會劣於限價」與使用情境（18 行）「約束最差可接受的成交（fill）價格」一致；「代價是…可能完全不成交（fill），使部位（position）失去保護」與 blockquote（20 行）同語。
- 「釋出（release）」（8、14 行）家族一致。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：譯註 2「原文範例敘述寫限價 "1.3000 USD"，而程式碼以 `Price::from("1.30000")` 表示——同一價格，字串位數僅是寫法差異」——與 EN 敘述（1.3000）／code（"1.30000"）兩處實況相符，屬澄清非矛盾。
- 跨頁：與 stop_market.md「停損限價委託（stop-limit order）則改為提供價格保護，但可能不成交（fill）」（stop_market.md:20）互相印證，兩頁對對方的描述對稱且同語。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro（FIX 行＋正文，12-14）→ Use cases→使用情境（18）→ Example→範例（24，含 code、詳見）→ Related guides→相關指南（83）。
- ZH 增設節位置與 orders 家族模板一致：導讀（6）、譯註（89，倒數第二 H2）；相關指南 3 條 1:1（85-87 行，含 `#trigger-type` 錨點）。

### 4. 自包含 ✅

- 8 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link stop_market.md／orders/index.md#trigger-type 錨點存在；emulated.md、execution/index.md 存在；檔頭 glossary/README 解析。
- 對外 URL 1 條（81 行 API 參考）——corpus 改寫慣例，譯註 4 明載；code block 自包含。

### 5. 精準度 ✅（譯註詞況過時除外）

- FIX 規格行「`FIX OrdType <40>=4` (Stop Limit)」逐字保留（12 行）。
- 使用情境「若市場跳空同時穿越觸發價與限價，該委託（order）可能不成交（fill），而使部位（position）暴露在無保護狀態」＝EN 11-12（gaps through both the trigger and limit…leave a position unprotected）——否定詞與後果鏈完整。
- 範例數值經 code 逐位元組比對覆核（`GBP/USD.CURRENEX`/`50_000`/`"1.30000"`/`"1.30010"`/`BidAsk`/`Gtd`）；譯註 3 的 `TriggerType::BidAsk`（BID_ASK）雙形對照屬實。
- **譯註 1 詞況宣稱與 glossary 現狀不符**（見 🟡）。

### 6. Signal/Noise ✅（譯註詞況過時除外）

- High Signal 充分：價格保護與停損市價的取捨（保護 vs 可能完全不成交的部位暴露風險）、敘述/code 價格位數差異澄清（譯註 2）、GTD 雙語言表達差異（譯註 3）、觸發型別 BidAsk 語義。
- Low Noise：譯註 1（詞況）為過時資訊（見 🟡），其餘資訊密度良好。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準（譯註詞況） | 91 | 譯註 1 宣稱「停損限價委託（stop-limit order）」為本頁起用的複合譯名、glossary 目前僅登錄通稱「停損單（stop order）」、此複合詞已列入 glossary 建議——**與 glossary 現狀不符**：glossary.md:196 已登錄 stop-market／stop-limit／market-to-limit 三詞對。同款過時宣稱家族共伴（limit_if_touched.md:94、market_if_touched.md:87、market_to_limit.md:76、stop_market.md:87）。 |
| 🟢 | 自洽（跨頁） | 91（vs 家族 4 頁＋limit_if_touched.md:94） | 「停損限價委託」詞況宣稱在本頁與 limit_if_touched 譯註兩處出現——修復時一併處理，統一為「已登錄 glossary（196 行）」句式。 |

### 改善建議

1. （🟡 應修）譯註 1 詞況段改寫為已登錄現狀。
2. （🟢 伴隨）與家族 4 頁同批處理。

### 結論

六維全數通過（內容面精準乾淨）；無 🔴、1 🟡（譯註 glossary 詞況宣稱過時——寫入時即不真）、1 🟢（家族共伴修復）。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同（含 DurationNanos 同步與 GTD 譯註更新落地）；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 四項（含附帶）全 PASS。可過 gate；🟡 修復屬譯註層、零正文風險。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
