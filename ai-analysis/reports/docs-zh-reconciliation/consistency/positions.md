# consistency 六維單檔檢查：positions.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/positions.md` | **評分**: 94/100

檢查基準：全文完整讀取（475 行，非 diff）；對照 EN 原文 `docs/concepts/positions.md`（544 行）；W2a 變更形態以 `git diff --stat` 機械確認（working tree 82 insertions／25 deletions，ZH 檔為未 commit 狀態）；6 個 code block 以 awk 抽取＋diff 逐位元組比對（6/6 相同，38 行對 38 行，diff exit=0）；工單四項重點的跨頁對照對象相關節完整讀取——`ai-analysis/docs-zh/concepts/execution/index.md`（OMS 配置節）、`execution/reconciliation.md`（翻轉/零軸穿越語彙）、`portfolio.md`、`greeks.md`、`data/instrument_close.md`（到期結算語彙），EN 對應節同步對照；改名殘留與舊語義殘留掃描 rg 機械執行（輸出重導檔案再讀）；config 類名與 codebase `.pyi` 互證。檢查日期：2026-10-17。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `1fc41099b61d5c0ccf73c0aa347828b8c3e22185`：`git hash-object docs/concepts/positions.md` 實算完全一致；`git status docs/concepts/positions.md` 乾淨（working tree EN 零變更）——對齊以來 EN 零 drift，freshness 宣稱準確（indexed identity 對比，非 HEAD-only）。
- W2a 變更形態屬實（diff 逐 hunk 核對）：HEDGING 重用已關閉 ID 語義反轉（舊「取代快取狀態，而不建立已關閉週期快照」→新「先封存已關閉週期，再取代快取狀態」）、虛擬翻轉 bullet＋路由兩段新增、快照節 NETTING 限定全撤（舊「保留已關閉的 `NETTING` 週期」／"In a `NETTING` system" 金句→雙 OMS 版本）、note 內 `LiveExecEngineConfig`→`LiveExecutionEngineConfig` 連結改名＋已刪 EN 句（Rust live runtime 無 cache adapter）移除、OMS 歸屬句重寫。receipt（`reports/docs-zh-reconciliation/receipts/positions.md`）§1 逐節處置表與 diff 全數吻合。
- 舊語義殘留掃描：`rg '不建立已關閉週期快照|只在 .NETTING|僅在 .NETTING|取代快取狀態，而不'` 對本檔 0 命中（exit=1）。
- 舊名殘留掃描（工單重點 3）：`LiveExecEngineConfig` 本檔 0 命中；`LiveExecutionEngineConfig` 2 命中（241 行連結、470 行譯註記載）；codebase 現名互證——`python/nautilus_trader/live/__init__.pyi:645` `class LiveExecutionEngineConfig`，與本檔用名一致。EN 源（docs/concepts/positions.md:288）同為新名。
- code block：6/6（python×5、text×1）與 EN **逐位元組相同**（awk 抽取 diff exit=0），皆英文註解塊、無翻譯介入面。

### 1. 自洽性 ✅（工單重點 1 過關）

- **HEDGING 語義反轉鏈自洽（工單重點 1）**：四處敘事互相咬合無矛盾——① 平倉節（60 行）：「無論哪種 OMS 類型，當部位之後以**同一 ID** 重開時，引擎會對已關閉狀態建立快照」；② HEDGING 節（182 行）：重用已關閉 ID →「**先封存**已關閉週期，**再取代**快取狀態」（順序語義與 ① 一致：封存先於取代/下一週期）；③ 虛擬翻轉 bullet（183 行）：建**新 ID**＋原始已關閉部位**留在快取**→「不需要已關閉週期快照」——理由是原部位自佔快取條目、殘餘量走新 ID，與 ② 的「重用舊 ID 才需封存」分工互斥完備；④ 快照節（222 行）：「同一 ID 重開→先封存；適用兩種 OMS；非虛擬 ID 的 HEDGING flip 走另一條路徑——重用該 ID 而不封存」。②與④表面張力（重用 ID 一個封存一個不封存）實為不同情境：②是「已關閉後由新成交重開」、④是「未經拆分的當前部位反轉」（從未 FLAT，無已關閉週期可封存）——由反轉會計節（122-128 行「未經拆分、直接套用到單一 Position 的反轉成交」的事件段重置）承接，鏈條封閉。此結構與 EN 213-216↔262-263↔134-148 逐點同構。
- **虛擬翻轉路由兩新段自洽（工單重點 1）**：185 行（後續成交跟隨目的地部位、引擎從保留歷史推導、快取恢復與作廢更正後仍可推導、歷史不完整或不明確時**拒絕成交**——拒絕主體是引擎對 fill 非 order，正確）與 187 行（虛擬 HEDGING 部位跨重開永遠保留重放歷史、即使 `carry_replay_events_on_reopen=False`）互為因果：後者是前者的持久化前提。與快照節 233 行「作廢修正會移動快照週期邊界→引擎以修正後歷史取代」相容——更正後歷史仍在，路由依據不滅。
- **反轉會計節自洽**：事件段重置三 bullet（`avg_px_open`＝反轉成交價、`avg_px_close=None`＋`realized_return` 歸零、`buy_qty`/`sell_qty` 重新起算）↔「只有平倉部分以前一個進場價實現 PnL」↔「realized_pnl 與手續費跨反轉累計、手續費只計一次」↔「重置不清除成交歷史、開倉時間戳或峰值數量」↔「先 FLAT 再重開則整個週期重置」——與屬性節 `entry`「部位反轉方向時會更新」（352 行）、`peak_qty`「當前週期」（355 行）、調整追蹤「重開時清除調整歷史」（158 行）全數一致；371 行交叉引用句與本節主張零偏離。「改變部位方向的數量調整不做相同重置」（130 行）與 PositionAdjusted 節（150 行 quantity 不變語義）介面分明。
- **結算三角自洽**：平倉節 57 行「合約到期結算則將其留空（closing order ID）」↔ 結算節 68 行「發出不帶平倉委託 ID 的 `PositionClosed`」↔ 屬性節 347 行「`closing_order_id`（若由**成交（fill）**平倉）」——三處互證，結算平倉不經 fill 故無 ID，屬性條件句精確排除該路徑。
- 語彙貫穿：封存（archive，已關閉週期）與快照（snapshot）的區分在 236 行 note 顯式定界（「此已關閉週期封存與可選的部位狀態快照不同」）；`snapshot_positions=True`（241 行 note）與 `carry_replay_events_on_reopen`（187 行）兩 config 語彙各自單一用名。
- 微幅字面變異（不影響語義）：「未經拆分」（122 行）vs「未拆分」（371 行）同指 unsplit；「淨額部位（position）」（21、190、202 行）vs H3 標題「淨部位（position）計算」（98 行）——後者 v1 既有（W2a 未觸及，receipt #6 A 類沿用），EN 兩處同為 "net position"。詳問題清單 🟢。

### 2. 矛盾性 ✅

- 頁內無自相矛盾。兩處需要甄別的並存陳述均為 EN 刻意結構的忠實鏡像：① 182 行（重用已關閉 ID→封存）vs 222 行（非虛擬 flip 重用 ID→不封存）＝不同生命週期狀態的兩條路徑（見第 1 節），EN 213-216 vs 262-263 同構；② 68 行（結算時發 `PositionClosed`）vs 70 行（結算後「引擎會記錄警告，不發出部位事件」）＝結算前後兩階段，EN 69 vs 71-74 同構。
- 跨頁無矛盾：與 execution/index.md 快照邊界語義互證——該頁「觸及較早週期的作廢會跨越週期邊界重建部位，移動其封存快照所描述的邊界……每個週期只計一次」與本頁 233 行「該修正會移動已儲存快照所描述的週期邊界……確保每個週期只計一次」同義（僅「封存快照」vs「已儲存快照」字面微差，見 🟢）；與 data/instrument_close.md 互補不矛盾——資料頁「收盤僅是參考資料，不代表發生過交易」（8 行）與本頁「以收盤價平倉當前週期，而不建立委託或成交」（66 行）一個講資料語義、一個講引擎入帳路徑，且資料頁 78 行「結算價不應假設能在該價位撮合」正與本頁無撮合設計同向。
- 反轉會計與 HEDGING 虛擬翻轉的介面無矛盾：未拆分反轉（單一 Position 事件段重置）vs 引擎拆分（120 行，平倉＋新開倉兩筆）兩路徑在本頁顯式並陳，與 NETTING 節「穿越零軸的成交會關閉當前週期，並在相反方向開啟新週期」（171 行）三者在「殘餘量如何起算」上口徑一致（新方向只含殘餘量）。

### 3. 順序 ✅

- EN 全部 13 個 H2 內容節在本頁 1:1 存在且順序一致：Overview→總覽（15）、Position lifecycle→部位生命週期（23）、Order fill aggregation→委託成交彙總（76）、Position adjustments→部位調整（132）、OMS types→OMS 類型與部位管理（161）、Position snapshotting→部位快照（208）、PnL calculations→損益計算（261）、Commissions and costs→手續費與成本（309）、Position properties→部位屬性與狀態（337）、Events and tracking→事件與追蹤（405）、Numerical precision→數值精度（425）、Integration→與其他元件的整合（448）、Related guides→相關指南（461）。
- H3 層級與順序全同：生命週期下 Creation/Updates/Closure/**Settlement at contract expiration**→建立/更新/平倉/**合約到期結算**（62 行，新節插位與 EN 59 行一致）；彙總下 Buy/Sell/Net position calculation/**Reversal accounting**→買入/賣出/淨部位計算/**反轉會計**（118 行，新節插位與 EN 128 行一致）；調整三節、OMS 三節、快照三節、PnL 四節、屬性六節均逐一對位。無跳級。
- ZH 增設節位置與 sibling 頁模板一致：導讀（7）、正文（11）、譯註（468，倒數第二 H2）；`:::` directive 9 組兩側序列完全相同（tip39→note144→warning189→tip204→note235→warning327→info401→tip421→warning444 ↔ EN tip34→note167→warning225→tip242→note280→warning381→info458→tip479→warning515）。
- 三處英文金句 blockquote（17、214-216、427-428 行）為 docs-zh 成文慣例（EN 關鍵句保留，譯文緊隨；portfolio.md 70/275 行同款），譯註 472 行已宣示。

### 4. 自包含 ✅

- 同頁錨點 3 條全數存在於 EN 目標頁：`#position-snapshotting`（60、120 行→EN 247 `## Position snapshotting`）、`#settlement-at-contract-expiration`（267 行→EN 59）、`#reversal-accounting`（371 行→EN 128）。
- 跨頁錨點 2 條存在：`execution/index.md#order-management-system-oms`（163 行→EN execution/index.md:92 `## Order management system (OMS)`）、`#position-replay-across-netting-cycles`（233 行→EN :160）。
- 相對路徑全數解析：檔頭 `../../glossary.md`、`../../README.md` 實存（ls 驗證）；正文/相關指南全部指向 `../../../docs/concepts/...` EN 路徑（events/、orders/、execution/index.md、portfolio.md），譯註 471 行宣示此改寫規則。442 行 `crates/model/src/position.rs` 路徑實存（ls 驗證）。
- 對外 URL 2 條（241 行 `LiveExecutionEngineConfig`、402 行 `Position` API 參考）為完整 https URL，譯註 470 行記載改寫理由；receipt §6 記錄 corpus link_check 1816 links all resolve（exit=0，含本頁新增 3 錨點）。
- inbound 回指（其他 ZH 頁指向本頁 EN 錨點）抽查可用：events/index.md→`#position-adjustments`（EN 150 實標題）、orders/advanced.md→`#base-currency-commissions`（EN 155）、events/position_opened.md→`#position-snapshotting`/`#currency-considerations`（EN 247/355）。
- 讀者無需外部資訊即可理解：OMS 歸屬、快照、反轉三個複雜概念均在本頁或明確連結的 EN 頁閉環。

### 5. 精準度 ⚠️（工單重點 2、3、4 過關；1 個 🟡 限譯註 meta 層）

- **OMS 歸屬語彙一致（工單重點 4）**：163 行「以 `OmsType.UNSPECIFIED` 配置的 strategy 使用**所屬執行客戶端**的 OMS 類型」＋「所有權（ownership）解析」——與 execution/index.md:103（「`UNSPECIFIED`：strategy 使用所屬執行客戶端的 OMS 類型」）、:122（OMS 配置節同語彙）逐字對齊；EN 兩源同為 "owning execution client's OMS type"（EN execution/index.md:100、positions.md:193）。舊譯「使用 venue 的 OMS 類型」已隨 diff 移除，殘留掃描 0 命中。
- **結算語彙與 portfolio/greeks 一致（工單重點 2）**：「結算」為 glossary 自然化詞（glossary.md:389 settle/settlement→結算），本頁 10 餘處裸用一致；「結算貨幣」（304、324 code 註解、369、434 行）單一用名，與 portfolio.md 成本貨幣（cost currency）語彙家族（17、32、95 行等）在「損益以成本貨幣計」介面一致（本頁 306 行↔portfolio.md 156、158 行）；greeks.md 零「結算」用例、無衝突，權利金（greeks.md:120/122/167 ↔ 本頁 279/331）同為 glossary C 表裸用，「非權利金」限定語（331、439 行）兩處對稱；「到期」與 greeks.md（162、172、270-272 行）、data/instrument_close.md（8 行「合約到期收盤（`CONTRACT_EXPIRED`）」、78 行「到期結算」）同族。`InstrumentClose`／`CONTRACT_EXPIRED` 型別名保留慣例與 data 頁一致。
- **`LiveExecutionEngineConfig` 改名零殘留（工單重點 3）**：本檔舊名 0 命中、新名 2 命中（241、470 行），codebase `.pyi:645` 現名互證，EN 源同步。注意：corpus 其他頁仍有舊名（見 🟢 鄰註），非本檔問題。
- 語義對 EN 零偏離抽查：結算節權威性句（70 行 "The first close applied to an instrument is authoritative"）、不贖回句（72 行）、回測/sandbox 句（74 行）、notional_value warning 三 bullet（327-335 行，含「**非權利金**反向部位」限定——receipt #17 點名的 C 級風險點已正確落地）、數值精度（2^53、15-16 位、`1e-15`、defi 16 位小數、`signed_decimal_qty()`）逐項與 EN 61-83、381-390、485-521 等值。
- ⚠️ 唯一精準度缺口在**譯註 473 行**：「反轉」對應 reconciliation 頁部位（position）方向翻轉語境的 **reversal**——機械驗證：`rg -i reversal` 於 EN/ZH reconciliation.md 與 EN/ZH execution/index.md **0 命中**（exit=1，輸出重導 wc -l=0）；reconciliation 頁該語境 EN 用詞為 **flip**（EN:335 "without flipping or reopening"、:902 "Position side flip"），ZH 譯「翻轉」（249、419、471、636 行）。即 reconciliation 頁不存在 "reversal" 一詞可供對應——概念對應（部位方向反轉情境）成立，但按字面到該頁查證會落空；且 receipt §3 glossary 建議（「reconciliation 頁亦有 reversal 語境」）重複同一歸屬，若照單收入 glossary 會固化錯誤歸屬。正文術語分工本身無誤（本頁 反轉↔reversal、翻轉↔flip，與 reconciliation 頁 翻轉↔flip 跨頁一致）。

### 6. Signal/Noise ✅

- High Signal 充分：兩新節承載不可從 API 簽名推得的行為契約——重用已關閉 ID 的封存順序、虛擬翻轉免快照的原因（原部位留快取而非丟棄）、路由歷史不完整時引擎拒絕成交的 fail-loud 邊界、結算「首個收盤權威／不重複結算／不贖回資產」三原則、事件段重置與整週期重置的界線、f64 精度邊界與法規場景替代方案——全為 high signal。
- 導讀（9 行）一段完成本頁定位且與實際節構逐項對映（PositionAdjusted、合約到期結算、OMS＋虛擬翻轉路由、反轉會計、快照、PnL、精度），W2a 已同步補入三個新主題。
- Low Noise 控制良好：屬性表逐欄譯且欄位名/API 名/enum 保留原文；code block 為 EN 逐字鏡像（diff exit=0）；屬性清單為 EN parity 的參考資料（翻譯語料職責所在）；譯註五條皆為可稽核的裁決紀錄（連結改寫規則、錨點清單、金句慣例、術語對應、import 查證——本頁確無 import 語境，宣稱屬實）。
- 引用語法：全部 `[描述](path)` 形，無裸 URL、無損壞語法、無 `@` transclusion。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準度 | 473（譯註） | 「反轉」對應 reconciliation 頁…語境的 **reversal**：reconciliation 頁（EN+ZH）與 execution/index.md（EN+ZH）`rg -i reversal` 0 命中；該頁對應語境 EN 詞為 flip（Position side flip）、ZH 譯「翻轉」。詞彙歸屬錯置（概念對應成立、字面歸屬不成立）；receipt §3 glossary 建議同源重複此錯置，需一併更正防止固化。 |
| 🟢 | 自洽（頁內） | 98 | H3 標題「淨部位（position）計算」vs 正文「淨額部位（position）」（21、190、202 行）——EN 兩處同為 "net position"。v1 既有（W2a 未觸及），語義無差。 |
| 🟢 | 自洽（頁內） | 122 vs 371 | 「未**經**拆分」vs「未拆分」同指 unsplit，字面微差；EN 兩處同詞。 |
| 🟢 | 自洽（跨頁） | 171（vs reconciliation.md:488 等） | 「穿越零軸」vs reconciliation 頁「零軸穿越（zero-crossing）」語序相反；EN 源本身分工（positions "crosses zero" 動詞 vs reconciliation "zero-crossing" 名詞），各自忠實，且譯註 473 行已顯式橋接。屬 glossary 層家族調和項（與 actors.md 報告「訂閱重播/重放」同類）。 |
| 🟢 | 精準（承襲 EN） | 13 | 正文 intro「在 `NETTING`…配置下保留已關閉週期」範圍窄於內文（60、222 行：兩種 OMS 皆封存）——EN 3-5 行同構 under-statement，譯文忠實鏡像；譯者不應單方改動（parity 優先），僅登記為 EN 上游改善項。導讀（9 行）已以「已關閉週期快照」正確概括全貌。 |
| 🟢 | 自洽（跨頁鄰註） | 241 | `LiveExecEngineConfig` 舊名在 corpus 其他頁殘留（cache.md:176/520/523/525、configuration.md:8/124/135/137），而 EN 兩頁已全改 `LiveExecutionEngineConfig`——**本頁零殘留**（重點 3 過關）；殘留頁屬各自 W2a 波次/doc-health 範圍，登記追蹤。 |

### 改善建議

1. （🟡 應修，限譯註）473 行改寫為事實歸屬，例：「『反轉』＝本頁 reversal（reversal accounting）；reconciliation 頁同情境（EN "flip"，如 Position side flip）譯『翻轉』，與本頁『翻轉（flip）』分工一致」——並同步更正 receipt §3 的 glossary 建議措辭，避免錯誤歸屬進入 glossary 決策。
2. （🟢 可選）98 行 H3 標題與正文統一為「淨額部位（position）計算」或反向統一；122/371 行 unsplit 擇一用字。
3. （🟢 可選）「穿越零軸/零軸穿越」登記為 glossary 層家族調和項（與 actors.md 報告的跨頁字級調和項同批處理）；未裁決前現狀無語義風險（譯註已橋接）。
4. （🟢 登記）`LiveExecEngineConfig` 殘留（cache.md、configuration.md）與 EN intro NETTING 限定 under-statement，兩項分別移交所屬頁對帳波次與 EN 上游，本頁不動。

### 結論

六維全數通過（精準度帶 1 🟡，限譯註 meta 層）；無 🔴、1 🟡、5 🟢（3 個跨頁/承襲 EN 項＋2 個 v1 既有字面微差）。工單四項重點全數過關：(1) HEDGING 重用已關閉 ID 語義反轉與虛擬翻轉路由兩新段自洽——封存順序、虛擬 flip 免快照理由、路由歷史與拒絕邊界、跨重開重放保留四個敘事互相咬合，與反轉會計/快照節鏈條封閉，表面張力（重用 ID 封存 vs 非虛擬 flip 不封存）實為不同生命週期路徑、EN 同構；(2) 「合約到期結算」「反轉會計」與 portfolio/greeks 結算語彙一致——結算自然化、結算貨幣單一用名、成本貨幣介面對齊、權利金/到期/非權利金限定語跨頁對稱，與 data/instrument_close.md 互補不矛盾；(3) `LiveExecutionEngineConfig` 改名本檔零殘留（舊名 0 命中、新名與 codebase `.pyi` 及 EN 源三方一致）；(4) OMS 歸屬語彙「所屬執行客戶端」與 execution/index.md 兩節逐字對齊、舊譯零殘留。機械基礎紮實：EN blob 宣稱實算一致零 drift（working tree 亦乾淨）、6/6 code block 逐位元組相同、舊語義/舊名殘留掃描雙零、5 條錨點＋inbound 回指全數解析、譯註宣稱逐條核實（唯一例外即 🟡）。可過 gate。
