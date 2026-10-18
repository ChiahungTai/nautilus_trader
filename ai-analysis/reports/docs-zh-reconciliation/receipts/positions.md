# Receipt：concepts/positions.md（W2a 尾批 A）

> 工單：docs-zh 對帳——單頁（W2a 尾批 A）· 2026-10-17
> 對照組：`docs/concepts/positions.md` @ `1c9513641e` → `55c0e82053`（`git diff 1c9513641e..55c0e82053`，163 insertions／82 deletions，>150 tier 重頁）
> 譯文：`ai-analysis/docs-zh/concepts/positions.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 1fc41099b61d5c0ccf73c0aa347828b8c3e22185`

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | Intro（This guide explains…） | A | EN 拆兩句＋`open‑close`→`open-close`（U+2011→ASCII），語義不變，沿用 |
| 2 | Overview | A | remain→stay 同義；沿用（blockquote 引文同步 U+2011→ASCII） |
| 3 | Position lifecycle > Creation／Updates | A | EN 無 diff，沿用 |
| 4 | Position lifecycle > Closure | C | 重譯：加粗 **net quantity becomes zero**；closing order ID 新增「合約到期結算則將其留空」；快照條件 `NETTING` OMS→「無論哪種 OMS＋同一 ID」（條件擴大屬 C 級） |
| 5 | Settlement at contract expiration（新節） | B | 全新翻譯（`InstrumentClose`/`CONTRACT_EXPIRED`/`PositionClosed` 型別名保留；首次套用收盤權威性、結算不贖回 venue 資產、回測/sandbox paper trading 保留模擬 venue 到期處理） |
| 6 | Order fill aggregation（買/賣/淨計算＋code block） | A | EN 無 diff，沿用 |
| 7 | Reversal accounting（新節） | B | 全新翻譯（引擎拆分 vs 未拆分反轉；事件段重置三 bullet；只有平倉部分實現 PnL、realized_pnl/手續費跨反轉累計；數量調整不做相同重置） |
| 8 | Position adjustments（含 base-currency commissions／funding／adjustment tracking） | A | EN 僅同義改寫（Selling→A sale of、If fills remain→After purge…）＋U+2011 連字符，語義不變，沿用 |
| 9 | OMS types 本體 | C | 重譯：「使用 venue 的 OMS 類型」→「使用所屬執行客戶端的 OMS 類型」（OMS 歸屬源變更）；「配置細節」→「所有權（ownership）解析」；連結 execution.md→execution/index.md（zh 已指 index 路徑，僅句構更新） |
| 10 | `NETTING` | A | EN 無 diff，沿用 |
| 11 | `HEDGING` | C | 重譯：重用已關閉 ID 的行為語義反轉——「取代快取狀態，而不建立已關閉週期快照」→「引擎會先封存已關閉週期，再取代快取狀態」；新增 bullet（虛擬翻轉建新 ID、快取保留原部位、不需快照）與兩段（翻轉後成交跟隨目的地部位＋歷史不完整拒絕；虛擬 HEDGING 永遠保留重放歷史） |
| 12 | Strategy vs venue OMS（表＋tip） | A | 僅 U+2011 連字符，沿用 |
| 13 | Position snapshotting（lead／Why／How／note） | C | 整節重譯：`NETTING` 限定全數撤除→「同一 ID 重開即封存，適用兩種 OMS」＋「非虛擬 ID 的 HEDGING flip 走另一條路徑」；note 重寫為兩 bullet（`snapshot_positions=True` 加「平倉時」）＋Redis/Postgres 後備與無後備時僅程序內發布；`LiveExecEngineConfig`→`LiveExecutionEngineConfig` API 改名同步；EN 刪除「Rust live runtime 無快取資料庫 adapter」句（見 §4） |
| 14 | Example scenario | A | EN 無 diff，沿用 |
| 15 | PnL > Realized | B | 首句加結算子句（連結 `#settlement-at-contract-expiration`）；公式 block 後新增「以權利金計價的反向金融商品用標準公式、以基準貨幣報告」段 |
| 16 | PnL > Unrealized／Total／Currency considerations | A | EN 無 diff／僅 U+2011，沿用 |
| 17 | Commissions and costs | C | `notional_value()` 錯誤條件改 `:::warning` 三 bullet，且限定詞語義收緊：「反向價格不為正」→「對**非權利金**反向部位傳入不為正的價格」（條件屬 C 級） |
| 18 | Position properties > Identifiers | C | `closing_order_id` 條件細化：「（若已平倉）」→「（若由成交（fill）平倉）」（結算平倉留空的新語義呼應 #4） |
| 19 | Position state | A | `Buy`/`Sell`→`BUY`/`SELL`（enum 大小寫機械）；is_open 措辭，沿用句構 |
| 20 | Pricing and valuation | A＋B | e.g.→for example 機械；新增「未拆分成交反轉時均價/報酬率重置、realized PnL 保持累計，見反轉會計」句（連結 `#reversal-accounting`） |
| 21 | Instrument specifications／Timestamps／Associated data | A | EN 無 diff，沿用 |
| 22 | Events and tracking | A | remain→stay／retain→keep 同義；沿用 |
| 23 | Numerical precision | C | 重譯：首段拆兩段；限制段改「數值限制」三 bullet（**數量**／**反向損益**——加「非權利金金融商品」限定——／**DeFi 精度**）；warning 僅句序重排（語義不變，沿用譯文） |
| 24 | Integration with other components | A | `:::note`→`:::info` 容器變更，內容沿用 |
| 25 | Related guides | A | EN 連結 `execution.md`→`execution/`；zh 已指 EN `docs/` 路徑，沿用 |
| 26 | （zh 專屬）導讀／譯註 | — | 導讀補「合約到期結算」「虛擬翻轉路由」「反轉會計（reversal accounting）」；譯註錨點清單更新（加兩新錨點）、execution.md→`execution/`、補「反轉」對 reconciliation 頁 reversal 語境的對應 |

統計：A 13 節（#1、2、3、6、8、10、12、14、16、19、21、22、24、25 中除列 B/C 元件外）；B 3 節（#5、7、15、20 的 B 元件）；C 6 節（#4、9、11、13、17、18、23）。新 EN 新增節 2 個（#5 合約到期結算、#7 反轉會計）全部譯出；EN 全域 U+2011 連字符清理不影響 zh 譯文（zh 原用 ASCII 連字符）。

## 2. C 類重譯要點（每節最易錯三件事）

- **#4 Closure**：① 快照條件從 `NETTING` 擴大到「任一 OMS＋同一 ID」——漏譯「under the same ID」會與 #13 虛擬 flip 例外矛盾；② 「A settlement at contract expiration leaves it empty」是「留空」不是「不記錄」；③ 加粗是 EN 刻意強調（**net quantity becomes zero**），須保留 bold。
- **#9 OMS types**：OMS 來源從 venue 改為「所屬執行客戶端（owning execution client）」——與 execution/index.md「OMS 配置」節同語彙；譯成「venue 的 OMS」即回歸舊語義錯誤。
- **#11 HEDGING**：① 重用已關閉 ID 行為整個反轉（舊：不建快照直接取代；新：先封存再取代）——這是本頁最高風險語義點；② 虛擬翻轉「不需要已關閉週期快照」的原因是原部位留在快取，非丟棄；③ 「It rejects fills」的拒絕主體是引擎對成交（fill），不是對委託（order）。
- **#13 Snapshotting**：① NETTING 限定全撤，但「非虛擬 ID 的 HEDGING flip 重用 ID 不封存」是新例外，漏譯會過度概括；② note 中 `snapshot_positions=True` 發布時機加了「或 closes」；③ `LiveExecEngineConfig`→`LiveExecutionEngineConfig` 為 API 改名，逐字核對（execution/index.md receipt #22 同一改名）。
- **#17 notional_value warning**：錯誤條件二多了「non-premium」限定——非權利金反向才檢查價格正性；漏譯會把權利金型反向商品也納入錯誤條件。
- **#18/#23**：`closing_order_id`「若由成交（fill）平倉」排除結算平倉；反向損益拒絕條件同樣加「非權利金」限定——兩處與 #15 權利金段互為呼應，需一起落地。

## 3. 新術語待辦（glossary 未收；本頁首現已括注，禁自改 glossary）

| 新術語 | 本頁譯名 | 建議 |
|---|---|---|
| reversal accounting | 反轉會計（reversal accounting） | 升 B 入表（主語境＝本頁反轉會計節；reconciliation 頁同語境 EN 用詞為 flip——"Position side flip"，譯「翻轉」，非 reversal） |
| virtual flip | 虛擬翻轉（virtual flip） | 升 B 入表（與 C 表 flip case「翻轉情境」家族對齊） |
| settlement at contract expiration | 合約到期結算（章題，未括注——結算為 C 詞自然化） | 維持自然化即可 |
| coin-settled options | 以幣本位結算的選擇權 | 描述性譯法，可不入表 |
| paper trading | sandbox paper trading（保留英文，A 表 sandbox/paper 延伸） | 建議 glossary A 表補「paper trading」條目明示保留 |
| destination position | 目的地部位（position）（描述性，未括注） | 不入表 |
| episode（新語境） | 事件段（glossary C 表，原 order book／BookSync 語境；本頁用於部位會計） | 語境擴充，提示 glossary 維護者留意（C 表註記仍寫 BookSync 語境） |

## 4. 待分流清單

**無**。EN 唯一整句刪除＝note 內「The Rust live runtime has no cache database adapter, so it rejects `snapshot_positions=true`; the interval setting still publishes snapshots.」——已驗證非移往他頁：`git grep -n "no cache database adapter" 55c0e82053 -- docs/` 零命中（另 "Rust live runtime" 僅命中 message_bus.md 無關句），屬 EN 直接刪除，譯文隨 C 類重譯移除，不入待分流。

## 5. 未涵蓋變更

**零**。163+/82− diff 的每個 hunk 均已逐節處置（重譯／新譯／沿用不變義）；無略過、無「只改 hash」段。兩新節（合約到期結算、反轉會計）與 HEDGING/快照節的新增段落全數譯出。

## 6. 驗證節錄（2026-10-17）

- 首跑（並行變更＝actors/options/rust 三檔期）`uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1803 link(s) all resolve`，exit=0（corpus 全綠，含本頁新增 3 個 EN 錨點連結：`#settlement-at-contract-expiration`、`#reversal-accounting`、既有 `#position-replay-across-netting-cycles`）。
- 首跑 `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → `[OK] term_gate: 302 strict B-pairs, 0 bare occurrences`，exit=0。
- 末跑（並行再落地 architecture/design_principles 兩檔後）：link_check → `[OK] link_check: 1816 link(s) all resolve`，exit=0；term_gate → exit=1，10 findings **全數位於 `developer_guide/design_principles.md`**（並行工單頁，本工單禁動）——歸因＝該頁並行變更引入（回呼／不變量／所有權／資料完整性等裸 B 詞），非本頁；兩次跑 `concepts/positions.md` 均 0 findings，本頁硬要求達成。後續處置建議：design_principles 所屬工單收線時修正。
- 硬 gate `--drift --en-ref` 未跑（模板禁令：dirty tree fail-closed；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作開始時 working tree 乾淨（`git status --short` 空輸出）；收尾時另有五檔被並行工單修改＋一份並行 receipt 新增：`ai-analysis/docs-zh/concepts/actors.md`、`architecture.md`、`options.md`、`rust.md`、`ai-analysis/docs-zh/developer_guide/design_principles.md`、`receipts/rust-concepts.md`（皆非本工單所動）。本工單僅改 `ai-analysis/docs-zh/concepts/positions.md` ＋本 receipt。§6 gate 計數隨並行落地演進（首跑 1803 links 全綠 → 末跑 1816 links 全綠；term_gate 首跑 exit 0 → 末跑 exit 1 全因 design_principles.md 並行引入的裸 B 詞）——計數差異（pilot 時 1671 links）歸因＝並行頁對帳淨增連結，本頁兩次均 0 findings。

## 8. 模板反饋

無新反饋。>150 tier 重頁全流程（節級就高＋C 類禁 hunk 貼補）可行；「EN 刪句是否有去處」用 `git grep <句子片段> <ref> -- docs/` 一次判定（本頁 §4 即此例），建議未來工單模板把這步列為待分流判定的標準動作。
