# Receipt: W1 orders 家族對帳（9 頁一批）

- 波次：W1 orders 家族（spawn 工單 2026-10-18）；模板＝per-page-workorder.md 多頁版
- 對齊區間：`a878206761..55c0e82053`（9 頁檔頭 baseline 同為 `a878206761` → EP EN source pin；HEAD 對本批 EN 檔案零後續 drift，已機械核對）
- 家族特性（本批 drift 同構性高，出自同一波 EN docs style pass）：①範例引言 `In the following example we create…` → `**Example**: create…` 句式（corpus 恰 9 處、全數落在本批 9 頁）；②U+2011 不斷行連字號→ASCII 正規化；③Related guides `../execution.md` → `../execution/`；④market／stop_market 使用情境兩段化＋關鍵語粗體（**no price protection**／**not a guaranteed fill price**）；⑤limit_if_touched／stop_limit Rust 範例 `3_600_000_000_000_u64` → `DurationNanos::from_mins(60)`（＋import）；⑥trailing 兩頁 None API 語義（`activation_price`／`trigger_price` 省略→立即啟動、觸發價由 `trailing_offset` 物化）收斂為 `:::info` admonition——與 orders/index.md 觸發類型／追蹤偏移類型的 `None` 語義（index.md:226、242「未指定…時以 `None` 表示，且對…無效」）同一詞彙場，兩頁譯文同語貫穿。
- EN diff 統計與 wave-plan 底冊一致（limit 7/7、limit_if_touched 10/10、market 9/8、market_if_touched 11/10、market_to_limit 5/5、stop_limit 9/9、stop_market 11/10、trailing_stop_limit 12/7、trailing_stop_market 11/10）。

## 逐頁分類與處置

| # | 頁 | EN diff | 分類 | 處置摘要 |
|---|---|---|---|---|
| 1 | limit.md | +7/−7 | A=2／C=1 | A：use-cases rewrap＋remain→stay unfilled（zh 正文「一直未成交」無感；blockquote EN 引句逐字同步）；Related guides `../execution.md`→`../execution/`（zh 原即連 `execution/index.md`，同目標無感）。C：範例引言重寫為 `**範例**：` 句式——market maker 子句獨立為「設定 5000 USDT 的限價，以扮演造市（market making）角色」（`5000 USDT` 逐字對齊 EN 無千分逗號，舊譯 5,000 一併對齊；尾冒號→句號）。 |
| 2 | limit_if_touched.md | +10/−10 | A=3／C=1 | A：U+2011→ASCII（zh 無感，blockquote 本就 ASCII）；use-cases rewrap＋句子重排（語義不變，zh 無感）；Rust code 逐字同步——新增 `use nautilus_core::DurationNanos;`＋`expire_time` 改 `DurationNanos::from_mins(60)`（EN Python 區塊未改，經 `git show 55c0e82053:` 核對，zh Python 保持奈秒整數＝正確同步）。C：範例引言重寫——「當市場到達 30,150 時以 30,100 限價」重組為「設定限價 30,100 USDT、觸發價 30,150 USDT」並列式（兩價格數字逐字核對 EN）。 |
| 3 | market.md | +9/−8 | A=3／C=1 | A：`reduce‑only`→`reduce-only`（zh 無感）；範例引言僅 lead-in 樣式變更（事實未動，尾冒號→句號）；execution link 無感。C：使用情境整節重組——單段→兩段（第二段獨立陳述無價格保護的代價）＋`**no price protection**` 粗體＋句子分割（「例子包括」對應 ". Examples include"，沿 adapters.md:845 先例）；blockquote 逐字更新（含粗體與句號分割）。 |
| 4 | market_if_touched.md | +11/−10 | A=2／C=2 | A：U+2011→ASCII（zh 無感）；use-cases rewrap＋remain→stay（zh「保持未成交」無感）。C-1 正文第二句語義重寫：主詞改換——「對多頭掛 SELL、對空頭掛 BUY 來停利」→「停利（take-profit）委託（order）會對多頭（LONG）部位（position）賣出，或對空頭（SHORT）部位（position）買入」（LONG/SHORT 括注補齊，對齊 stop_market 家族成稿形）。C-2 範例引言重寫——「以 10,000 觸發價…有效直至另行通知」重組為「設定觸發價 10,000 USDT，並讓委託（order）在另行通知前持續有效」。 |
| 5 | market_to_limit.md | +5/−5 | A=3 | U+2011→ASCII ×2（zh 正文無感；blockquote 引句內 U+2011 逐字同步為 ASCII）；use-cases rewrap（無感）；範例引言僅 lead-in 樣式變更（`**範例**：`＋尾冒號→句號）；execution link 無感。 |
| 6 | stop_limit.md | +9/−9 | A=3／C=1 | A：U+2011→ASCII；use-cases rewrap＋"such as for"→". Examples include"（語義不變）；Rust code DurationNanos 同步（同 limit_if_touched）。C：範例引言重寫——「市場觸及 1.30010 時以 1.3000 限價」→「設定限價 1.3000 USD、觸發價 1.30010 USD」。附帶：譯註 GTD 到期記述因 code 變更失準（舊稱「奈秒」），更新為「Rust 端以 `DurationNanos::from_mins(60)` 表示，Python 端仍以奈秒整數 `3_600_000_000_000` 表示」。 |
| 7 | stop_market.md | +11/−10 | A=2／C=2 | A：U+2011→ASCII；execution link 無感。C-1 使用情境重組——兩段化＋`**not a guaranteed fill price**` 粗體＋句子分割；blockquote 逐字更新（bold＋stay unfilled）。C-2 範例引言重寫——「以 100,000 觸發價…在另行通知前持續有效」→「設定觸發價 100,000 USDT，並讓委託（order）在另行通知前持續有效」（與 market_if_touched 同款尾句對稱）。 |
| 8 | trailing_stop_limit.md | +12/−7 | A=2／B=1／C=1 | A：U+2011→ASCII；execution link 無感。B：新增 `:::info` admonition——None API 語義（`activation_price`／`trigger_price` 兩者皆省略→立即以當前市場啟動；第一次更新時觸發價由 `trailing_offset` 物化（materialize）），譯文與 trailing_stop_market 成稿同語；落點依 EN 版序＝code 區塊後、「詳見」之前（初稿誤置於詳見之後，自校修正）。C：範例引言重寫——四句重構（建立→以 0.71000 限價起掛→0.72000 啟動→距 ask 0.00100 停損偏移追蹤→另行通知前持續有效），偏移值逐字核對。 |
| 9 | trailing_stop_market.md | +11/−10 | A=3／B=1 | A：U+2011→ASCII；use-cases remain→stay（zh「保持未成交」無感）；範例引言僅 lead-in 樣式變更（尾冒號→句號）。B：既有 "If both…" 敘述句改為 `:::info` admonition＋句子分割（語義不變、載體變更）——與 trailing_stop_limit 新增 admonition 兩頁同語（None API 語義貫穿）。附帶：譯註引用該句的引文同步新句式（「第一次更新時，其觸發價會由 `trailing_offset` 物化（materialize）」）。 |

分類統計（節級單元）：A=23 / B=2 / C=9（合計 34 單元；market／market_to_limit／trailing_stop_market 的範例引言僅 lead-in 樣式變更計 A，其餘 6 頁範例引言含事實重組計 C）。

## C 類重譯要點（各節最易錯三件事）

- **market／stop_market 使用情境重組**：①兩段化切點——第一段終於「例子包括…」（使用動機），第二段獨立陳述風險代價，粗體句不可留在第一段；② `**no price protection**`／`**not a guaranteed fill price**` 是 EN 刻意的粗體強調，zh「**沒有價格保護**」／「**不是保證的成交（fill）價格**」必須同步粗體，不可回退為普通句；③句子分割後列舉連接詞（舊譯「而且」「：」）須移除——三個短句各自獨立成句。
- **market_if_touched 正文第二句**：①主詞改換——EN 由「a SELL order against a LONG position or a BUY order against a SHORT position」改為「A take-profit order sells… or buys…」，動詞 sell/buy 歸屬停利（take-profit）委託（order），不可殘留舊譯「掛 SELL 委託／掛 BUY 委託」的靜態描述；② LONG／SHORT 括注補齊（對齊 stop_market 成稿形「多頭（LONG）部位（position）」）；③ "take profit" 此處為動詞組（停利出場），非名詞停利單。
- **各頁範例引言（`**範例**：` 句式）**：①事實重組——「at X once the market reaches Y」一律改為「設定限價 X、觸發價 Y」並列式，兩個價格數字逐一與 EN 逐字核對（limit 頁 EN 為 `5000 USDT` 無千分逗號，譯文不可寫 5,000）；② "active until further notice" 尾綴改為獨立句「並讓委託（order）在另行通知前持續有效」（mit/stop_market 對稱形）；③ trailing_stop_limit 四句順序（起掛限價→啟動→偏移追蹤→持續有效）依 EN 不可調換；④引言尾冒號→句號。
- **trailing 兩頁 None API admonition**：① `:::info` 落點＝code 區塊之後、「詳見」之前（EN 版序；trailing_stop_limit 初稿錯置於詳見後已修正）；②句子分割——「…立即啟動。第一次更新時，其觸發價會由 `trailing_offset` 物化（materialize）出來。」兩頁必須同語；③ 物化（materialize）為 B 詞逐次括注；省略＝None 語義與 index.md 觸發類型／追蹤偏移類型節的 `None` 表述同場，不可引入第二種說法。

## 新術語待辦（禁自改 glossary——交主 session 裁定）

- 本批零新增：出現詞彙均為 glossary 既有（物化（materialize）、追蹤偏移（trailing offset）、觸價（touch price）、基點（basis point）、停利（take-profit）、造市（market making）、有效時間（time-in-force）等）。
- 觀察（非本批工單範圍、未動）：9 頁譯註多處「為 glossary 未登錄的新譯名——均建議入表」記述已過時——glossary B 表已收錄停損市價／停損限價／市價轉限價（glossary.md:195）、MIT/LIT（:196）、trailing 兩式（:197）、釋出（release）（:200）、追蹤偏移（:201）、啟動價格（:202）、基點（:203）、觸價（:204）。屬 zh 側陳述一致性，留主 session 裁定是否批次清理。

## 待分流清單

無——diff 區間內無 EN 內容移往他頁（`../execution.md`→`../execution/` 為連結路徑形式變更，zh 原即連 `execution/index.md` 同目標，非內容搬移）。

## 未涵蓋變更聲明

**未涵蓋變更＝零**：各頁 `git diff a878206761..55c0e82053 -- <en>` 產生的每個 hunk 均已分類並處置（上表）；hunk 外 EN 內容零變更、對應既有譯文未動。EN 區間內的全 corpus 變更（其他頁）不屬本工單範圍。

## 檔頭更新（9 頁）

- `最後對齊` 全數 `a878206761` → `55c0e82053`，同行附加 `EN blob: <sha>`（bar.md 先例單行格式）。
- blob 對照（`git rev-parse 55c0e82053:docs/concepts/orders/<頁>.md`）：limit `c703f571…`、limit_if_touched `84840f6a…`、market `8be8a33f…`、market_if_touched `c77f9a16e…`、market_to_limit `72c5d343…`、stop_limit `f6910408…`、stop_market `7335414a…`、trailing_stop_limit `d314cab2…`、trailing_stop_market `47a42360…`（全碼已寫入各頁檔頭）。

## 驗證證據

| gate | 指令 | exit code | 輸出尾行 |
|---|---|---|---|
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | 0 | `[OK] link_check: 1986 link(s) all resolve` |
| term_gate（corpus 全量） | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 0 | `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences` |

- 首輪 term_gate `exit=1`：2 筆 findings 均在 `developer_guide/index.md`（併行 worker 的未提交新行「回呼」裸用；findings 清單僅列該頁＝本批 9 頁 0 findings）。該併行變更於量測後被其 worker 自行修正，重跑 term_gate 與 link_check 全綠（上表為最終態量測）。兩輪輸出存 `.agent-tmp/w1-orders-term-gate{,-2}.txt`、`.agent-tmp/w1-orders-link-check{,-2}.txt`。
- link_check 1979（w1-data 時點）→1986：增量來自併行 worker 的未提交頁面；本批 9 頁零新增／零移除連結（僅改文字與新增非連結內容）。
- 🔴 依模板禁跑 `--drift --en-ref`（dirty tree fail-closed 設計行為）；commit 後由主 session 統一驗。
- 殘留機械檢查（9 頁）：`rg '以下範例'`＝0 命中；`rg '3_600_000_000_000_u64'`＝0 命中（Python 區塊奈秒整數為 EN 既有、非 `_u64` 形）；U+2011 掃描＝0 命中（market_to_limit blockquote 已同步 ASCII）；`DurationNanos::from_mins(60)` 出現於 limit_if_touched／stop_limit 兩頁 Rust 區塊（與 EN 一致）。
- 本批 9 頁 diff 統計＝42 insertions／30 deletions。

## 併行變更聲明

工作期間 working tree 另有多批併行 worker 未提交變更（`concepts/data/`、`concepts/events/`、`concepts/instruments/` 各頁 modified；`developer_guide/index.md` modified；receipts `w1-data.md` 等 6 份 untracked）——無檔案重疊，本批僅動 `concepts/orders/` 9 頁＋本 receipt。gate 計數（1986 links／330 pairs）為含併行變更的合併 working tree 狀態量測；首輪 term_gate 的 2 筆 findings 全數歸因 `developer_guide/index.md`（併行 worker in-flight 編輯），非本批頁面，重跑後全綠、無歸因爭議。

## 模板反饋

- 本批 9 頁 drift 高度同構（`**Example**: create` 句式恰 9 處全落本批＋同款連字號／連結正規化）——家族工單派工注記可預告「家族共用變更形態」與分型判準（lead-in 樣式變更＝A vs 價格事實重組＝C），減少逐頁重判成本。
- B 類 admonition（無標題裸 `:::info`）zh 直接沿用、無 term_gate 額外風險；但落點順序（code 後、API 參考前）需對照 EN 版序——本批 trailing_stop_limit 初稿即誤置於「詳見」後，自校修正；建議模板 B 類檢查點加列「admonition 落點版序」。

## 接手複驗紀錄（2026-10-18，續任 worker）

前任 worker 因額度中斷，本 session 接手；working tree 已有 9 頁編輯＋本 receipt 初稿（上方全部內容）。接手後**未採信 self-report，逐項機械複驗**：

- **逐頁盤點＝9/9 完整、零補完動作**：每頁重取 `git diff a878206761..55c0e82053 -- docs/concepts/orders/<頁>.md` 全部 hunk，對照 working tree 譯文逐 hunk 核對（blockquote 逐字、範例並列式價格數字逐字、`DurationNanos` import＋`from_mins(60)`、market／stop_market 兩段化＋粗體同步、mit 主詞改換＋LONG/SHORT 括注、trailing 兩頁 `:::info` 同語且落點＝code 後詳見前、stop_limit 譯註 GTD 敘述更新）——**未發現任何未處置 hunk／殘留舊語義／未譯新段**。
- **檔頭 blob 機驗**：9 頁 `EN blob:` 全數與 `git rev-parse 55c0e82053:docs/concepts/orders/<頁>.md` 相符（limit `c703f571…`、limit_if_touched `84840f6a…`、market `8be8a33f…`、market_if_touched `c77f9a16e…`、market_to_limit `72c5d343…`、stop_limit `f6910408…`、stop_market `7335414a…`、trailing_stop_limit `d314cab2…`、trailing_stop_market `47a42360…`）。
- **EN diff 統計覆核**：9 頁 `+85/−76`（逐頁 7/7、10/10、9/8、11/10、5/5、9/9、11/10、12/7、11/10）與上表一致；EN 側 `55c0e82053..HEAD` 對 `docs/concepts/orders/` 零後續變更（diff stat 空輸出）。
- **家族語彙**：`釋出（release）`、`追蹤偏移（trailing offset）`、`基點（basis point）`、`停利（take-profit）` 與 index.md／advanced.md 用法一致；trailing 兩頁 `:::info` 的省略→None 語義與 index.md:226／242（「未指定…時以 `None` 表示」）同詞彙場、兩頁同語；`#trigger-type`／`#trailing-offset-type` 錨點連 EN 頁（corpus 慣例）。
- **殘留掃描（重跑）**：`rg '以下範例'`＝0；`rg '3_600_000_000_000_u64'`＝0；U+2011 掃描（整個 orders/ 目錄含 index/advanced/emulated）＝0。
- **本批 diff 統計覆核**：working tree 9 頁 `42 insertions(+)／30 deletions(-)`，與上節記錄一致——前任編輯範圍＝9 頁＋本 receipt，無中途半套狀態。
- **gate 重跑（本 session 獨立量測，輸出存 `.agent-tmp/w1-orders-takeover-{link,term}.txt`）**：
  - link_check：`exit=0`，尾行 `[OK] link_check: 1986 link(s) all resolve`
  - term_gate：`exit=0`，尾行 `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences`（corpus 全綠；本批 9 頁 0 findings 硬要求滿足）
- 接手結論：前任工作已完成至驗證階段，本 session 僅補本複驗紀錄；9 頁零改動。
