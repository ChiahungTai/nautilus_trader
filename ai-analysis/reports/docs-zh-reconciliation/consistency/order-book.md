# 文檔品質檢查報告 — order_book.md（concepts）

**檔案**: `ai-analysis/docs-zh/concepts/order_book.md`（295 行，working tree 未 commit 版本，W2a 對帳後複驗）
**基準**: EN `docs/concepts/order_book.md`（332 行，blob `edbbd75312777a1b6e432e4dc43bdec280ea622f`，對齊 commit `55c0e82053142bce3a5cba4de4221d3929c2d3bc`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔＋R5 獨立對照（gate 第 7 項）
**整體評分**: **98/100**（🔴 0／🟡 0／🟢 5；機械驗證全綠，R5 四項全 pass）

## 第 0 節：對齊宣稱機械驗證

| 宣稱 | 驗證 | 結果 |
| --- | --- | --- |
| 檔頭 EN blob `edbbd75312777a1b6e432e4dc43bdec280ea622f` | `git hash-object docs/concepts/order_book.md` → `edbbd75312777a1b6e432e4dc43bdec280ea622f` | **相等** → EN 新鮮 |
| 對齊 ref `55c0e82053` | `git rev-parse 55c0e82053:docs/concepts/order_book.md` → 同 blob；`diff <(git show 55c0e82053:...) <(worktree)` 空 | **ref == worktree 逐字相同** |
| EN 檔乾淨 | `git status --porcelain docs/concepts/order_book.md` → 無輸出，exit 0 | **乾淨** |
| ZH 檔狀態 | `git status --porcelain` → ` M ai-analysis/docs-zh/concepts/order_book.md`（未 commit，工單宣告的正常狀態） | 符合預期 |

## 機械驗證證據

| 檢查 | 命令 | 結果 |
| --- | --- | --- |
| code blocks byte diff | 自寫腳本抽取兩檔 fenced blocks 逐一 byte 比對（EN 取自 `git show 55c0e82053:docs/concepts/order_book.md`） | **10/10 IDENTICAL**（python 2＋rust 8；lang 與位元組數全等，527/180/191/749/116/466/452/217/194/467 bytes）——含 `managed=False`、`interval_ms=1000`、`Some(10)`、`500_000_000`、`Decimal::new(1, 2)` 逐位元組 |
| 舊語義殘留（本檔） | `rg "OrderBookDepth10\|subscribe_book_depth10\|最多 10 層\|10 levels\|拒絕亂序" <本檔>` | 正文 **0 命中**；唯一 1 筆在譯註 L293（改名變更記錄，屬合規 changelog 類，同 strategies.md L992／actors.md L487 先例）；「最多 10 層」「10 levels」「拒絕亂序」全檔 **0 命中** |
| 標題對位 | 自寫腳本比對 `^#{2,4} ` | 正文 **14/14 H2/H3 同序同級**（ZH 另有 導讀/正文/譯註 corpus 包裹層）；EN 14 個標題無缺漏無跳級 |
| directive 序列 | 自寫腳本比對 `:::` 行 | **6/6 同序**：`:::note`（L18）→ `:::note`（L30）→ `:::warning`（L284），閉合 `:::` 全成對 |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（全 corpus 0 findings；本頁 0 hit） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（全 corpus 連結皆解析） |
| 對外 URL | `curl -sI https://nautilustrader.io/docs/python-api-latest/model/book.html` | **HTTP 200** |
| 同頁錨點 | EN `### Status and time filtering`（EN L268）→ 錨點 `#status-and-time-filtering` | 存在；ZH L191 連結可達（譯註宣告之 EN 路徑＋錨點慣例，positions.md L60 同構） |
| 相對路徑 | `ls` 逐一 | `ai-analysis/glossary.md`、`ai-analysis/README.md`、`docs/concepts/order_book.md`、`docs/concepts/data/order_book_delta.md` 皆存在 |
| W0 mapping 對照 | 讀 `w0-mapping.md` §4＋掃 `data/order_book_depth.md` | 一致：depth 頁標題/導讀/正文 3 處 prose 已用 `OrderBookDepth`（L1/L9/L13），舊碼範例（L42/53/71/93）按宣稱保留；`data/index.md` 小寫 `order_book_depth10` catalog 字面恰 **1 筆**（現 L1059；W0 記 L861——並行波次編輯致行號漂移，內容宣稱仍成立） |

## 檢查結果

### 1. 自洽性 ✅

- **book 層級詞族貫穿一致**：`L3_MBO`／`L2_MBP`／`L1_MBP` 全頁 10 餘處原文形態零變體（L9、L26-28、L31、L46-52、L122-125、L147）；層級描述（MBO 逐筆以 ID 為鍵／MBP 按價格聚合／BBO 最佳報價層）與 EN 三 bullet 逐義對位。
- **深度（depth）語義通用化落地**：全頁無固定檔數語義；L48 code comment 逐字保留 EN `# Depth snapshots (adapter default; venue limits apply)`（byte diff 已證）；L73 `depth=None`＝adapter 預設值語義正確。
- **序列→序號一致**：`sequence` 一律譯「序號」（L138/141/143），與 data/order_book_delta.md L32、order_book_deltas.md L23 跨頁同詞。
- **高水位語彙一致且已記事**：L9/143/145 均為「序號高水位（high-water）」形態；譯註 L293 記明沿 glossary L210「高水位（high-watermark）」B 詞族＋原文拼法差異——宣稱經查屬實（event_sourcing.md 全頁同詞族）。
- **managed 詞族一致**：managed book／managed 訂閱／managed 深度訂閱（L69-71）＋`managed=False`/`managed=True` code 形態（L49/71）＋「未受管理」（L73，unmanaged 描述譯）——語域統一，未混用「受管理 book」等另形。

### 2. 矛盾性 ✅

- **頁內零矛盾**：亂序「套用而不是拒絕」（L133）與 `L1_MBP` 例外「跳過並發出警告」（L147）為 EN 原文的主規則＋例外結構，正確並存；三種清空的高水位方向（不帶旗標重設／帶旗標保留／單側保留，L143-145）與「`sequence` 除了完整清空外永不回退」（L133）銜接一致；managed 衝突拒絕（L69）與 unmanaged 並存（L71）無過度禁止。
- **跨頁（data/order_book_delta.md、order_book_deltas.md、order_book_depth 相關頁、adapters 頁）**：data 三頁對「亂序/拒絕/高水位」語義 **0 命中**（無舊語義矛盾源）；adapters.md（對齊 `6eb86259e5`）**無任何 book 深度語彙**，無矛盾向量。舊名 `OrderBookDepth10` 的跨頁殘留全部位於 (a) W0 已宣告保留區（order_book_depth.md 舊碼範例、data/index.md catalog 字面）或 (b) 對齊舊 ref 的 drifted 頁（order_book_delta.md L8 連結文字、quote_tick.md L8/75、overview.md L122、backtesting/data-and-venues.md L81）——屬後續波次既有追蹤項，非本頁引入的矛盾（🟢-3 記錄）。
- **與 W0 mapping 宣稱一致**：改名遷移列宣稱與 depth 頁現況相符（見證據表末行）。

### 3. 順序（對照 EN）✅

正文 14 個 H2/H3 與 EN 完全同序同級（機械比對）：Book types→Subscribing（含 Managed book H3）→Accessing→Analysis→Integrity checks→Pretty printing→Own order book（生命週期→稽核→查詢→過濾檢視→狀態與時間過濾五個 H3）→Binary markets。EN 新增的唯一 H3（Managed books and shared subscriptions，EN L66）與完整性檢查三段新內容全數在位。`:::` directive 三組同序同型。導讀/正文/譯註為 corpus 包裹層，非偏差。

### 4. 自包含 ✅

檔頭 blob 與當前 EN hash-object 相等且 ref==worktree（新鮮）；link_check 全 corpus 綠；本頁 5 個相對連結與 1 個外連全部解析（外連 HTTP 200 實測）；L191 EN 路徑＋錨點連結的目標錨點存在。譯註 5 條宣稱逐一核驗屬實：①URL 改寫慣例＝strategies.md L39 同構；②錨點改指 EN＝positions.md L60 同構；③暫譯清單與 glossary 現況相符（未登錄屬實）；④改名／高水位詞族／亂序過時先例（reconciliation.md L704「亂序回報」、L176「過時」）屬實；⑤A 類保留詞（order book/book/delta/BBO/market-by-order/market-by-price）全頁確無「訂簿」字樣、無 v1 深層 import。

### 5. 內容精準度 ✅

- **10/10 code blocks 與 EN 逐位元組一致**（含 `managed=False` 參數、handler 簽名、`book_check_integrity` 家族、`filtered_view` 五參數形、parity 合併範例）。
- **數字逐字**：0.40 NO 買價→0.60 YES 賣價（L259＝EN L302）；Update 4 狀態／Removal 6 狀態清單零增減（L175-176＝EN L205-208）；`OwnBookOrder` 10 欄位全在位（L180-189＝EN L212-221）；公式 `ts_accepted + accepted_buffer_ns <= ts_now` 逐字（L242＝EN L280）。
- **API 名／錯誤變體逐字**：`book_check_integrity`、`apply_delta`/`apply_deltas`、`BookIntegrityError::InstrumentMismatch`/`NoOrderSide`/`AmbiguousOrderSide`、`audit_open_orders`、`Cache::audit_own_order_books`、`combined_with_opposite`、`clear_bids()`/`clear_asks()`/`clear()` 全部與 EN 原文形態一致。
- **C 類語義要點無窄化**：L3 不變量句「同一 ID 在不同價格重複出現時…會移到新檔位」（L26）保留 EN 狀態式觸發面；NoOrderSide 條件句「對非零的 order ID，方向為 `None` 的 delta」（L131＝EN L141）；「仍可能清理」（L168＝may still clean up）保留或然語義。

### 6. Signal/Noise Ratio ✅

High signal 充分：managed 訂閱衝突矩陣與 `depth=None` 非萬用字元、亂序套用＋高水位保護＋三頻率三清空、own book 資格三條件＋emulated／quote-quantity 加入時點、生命週期 4+6 狀態、稽核集合三來源、過濾檢視五參數與時間過濾的 `ts_now` 依賴、parity 轉換雙向——全部落地且與 EN 對位。兩條 EN 引文塊（L15-16、L129）為 corpus 既有慣例（HEAD 版已存在；L129 已同步 EN 加粗）；譯註 5 條皆為決策記錄非流水。

## R5 獨立對照（receipt §C 要點逐項對 EN 複核，不抄 receipt 結論）

| # | 要點 | 對 EN 驗證 | 結果 |
| --- | --- | --- | --- |
| R5-1a | 亂序 delta 套用而非拒絕；`ts_last`/`sequence` 高水位不回退 | ZH L133＝EN L146-148：「**套用而不是拒絕**」＋「受保護的只有 book 的詮釋資料（metadata）：`ts_last` 永不回退；`sequence` 除了下述完整清空之外也永不回退」——回退許可正確限定為「跨清空事件」 | **pass** |
| R5-1b | 過時警告頻率三 bullet | ZH L137-139＝EN L153-156：增量每筆一次／快照每份一次（含 `F_SNAPSHOT` 批次或單筆兩形＋重建 delta 共用序號時間戳）／深度快照一次（單次更新取代整個 book） | **pass** |
| R5-1c | 清空序號重置三 bullet＋快照回報＋`L1_MBP` 例外 | ZH L141-147＝EN L158-168：不帶旗標完整清空先對照舊高水位再成新高低水位＋`clear()` 行為；帶旗標保留；`clear_bids()`/`clear_asks()` 保留；快照回報「不依賴其中每筆 delta 是否真的到達 book」；quote/trade 驅動 `L1_MBP` 為例外（過時 tick 跳過＋警告＋book 不變） | **pass** |
| R5-1d | NoOrderSide 條件句 | ZH L131＝EN L141-144：「對非零的 order ID，**方向為 `None` 的 delta**」先查階梯（ladder）快取；無快取→`Add` 回 `NoOrderSide`、`Update`/`Delete` 跳過；兩側皆有→`AmbiguousOrderSide`＋跳過附警告 | **pass** |
| R5-2a | 資格條件含「不由 order emulator 持有」 | ZH L164＝EN L191-192：帶價格＋不用 `IOC`/`FOK`＋**不由 order emulator 持有**三條件俱全 | **pass** |
| R5-2b | emulated／quote-quantity 兩 bullet（＋終態事件） | ZH L166-168＝EN L194-197：emulated「只在釋出（release）時加入」；quote-quantity「一旦某次更新把它的數量轉換為基準（base）單位，即加入」；終態「仍可能清理」 | **pass** |
| R5-2c | 生命週期三 bullet＋外部執行客戶端句 | ZH L174-176＝EN L203-208：加入（提交期間／對帳物化／**送往外部執行客戶端的委託在自己的第一個委託事件時加入**）／更新 4 狀態／移除 6 狀態 | **pass** |
| R5-2d | 稽核「附警告移除」＋active-local 來源 | ZH L195＝EN L228-231：「移除並發出警告」（非舊語義稽核錯誤）；集合＝未成交（fill）委託（open order）＋在途（in-flight）＋**active-local** 三類；「事件處理與 venue 延遲窗口內非終態條目保留」 | **pass** |
| R5-3 | Managed book 新節五要點 | ZH L69-80＝EN L66-89：managed 深度與 managed delta/間隔衝突→引擎拒絕（L69）；`depth=None` 選 adapter 預設**非萬用字元**（L73）；消費端需在 client/book 型別/深度/參數一致＋unmanaged 例外＋退訂保留來源（L73）；間隔交付＋`OrderBookDepth` 不更新 delta 管理 book（含回測）＋重放兩模式（L75-78）；feed 中斷計時器續發布最後快取（L80） | **pass** |
| R5-4 | API 改名合約（crates 取證） | `crates/model/src/data/depth.rs:56` `pub struct OrderBookDepth`（bids/asks 為 `SmallVec<[BookOrder; DEPTH_INLINE_LEN]>` 變動深度，非固定 10）；`crates/trading/src/python/strategy.rs:2652-2654` `#[pyo3(name = "subscribe_book_depth")]` 簽名 `(instrument_id, book_type, depth=None, client_id=None, managed=false, params=None)`——**新名與 `managed` 參數（預設 False）實存**；`crates/common/src/actor/data_actor.rs:4641` Rust 側 `pub fn subscribe_book_depth(..., managed: bool, ...)`；`subscribe_book_at_interval` 同在（strategy.rs:2690） | **pass** |

**R5 彙總：4/4 項全 pass**（含 10 個子項）。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | — | — | 無 |
| 🟢 | 殘留掃描註記（合規） | L293（譯註） | `OrderBookDepth10`/`subscribe_book_depth10` 字串在改名 changelog 記述中出現——屬遷移記錄非舊語義使用；未來若跑排除上下文的舊名自動掃描需將譯註列白名單（同 strategies.md L992／actors.md L487 先例）。無動作 |
| 🟢 | 自洽（括注位置） | L182 vs L133/L141 | 「venue（交易場所）」括注在 L182，但 venue 於正文首現更早（L133、L141 未括注）——glossary L23 措辭為「prose 首現**可**括注一次」（許可式），非違規；可選改善見建議 2 |
| 🟢 | 跨頁觀察（非本頁缺陷） | order_book_delta.md L8、quote_tick.md L8/75、overview.md L122、backtesting/data-and-venues.md L81 | 舊名 `OrderBookDepth10`／「固定十檔」語義殘留於對齊舊 ref（`2b5a5534e4` 等）的 drifted 頁——屬後續波次既有追蹤項；本頁與其並存不構成本頁矛盾，列供看板調度 |
| 🟢 | W0 記錄行號漂移 | w0-mapping.md §4（記 index.md L861） | `data/index.md` 小寫 `order_book_depth10` catalog 字面現況恰 1 筆但在 **L1059**（並行波次編輯致位移）——內容宣稱仍成立；W0 文件不宜被當作行號穩定引用。本報告唯讀不修 |
| 🟢 | 詞形複合 | L195 | 「未成交（fill）委託（open order）」內嵌（fill）於 glossary 詞頭「未成交委託（open order）」（L161）——corpus 廣用複合形（live.md／developer_guide/adapters.md 等），term_gate 綠。無動作 |

## 改善建議

1. 無必改項（🔴/🟡 皆零）。
2. （可選）把「venue（交易場所）」括注移至正文首個 venue 出現處（L133），與 glossary「首現括注」的意旨更貼合；單點編輯。
3. （看板）🟢-3 跨頁舊名残留頁（delta/quote_tick/overview/data-and-venues）與 depth 頁內容對齊，維持後續波次排程即可；本頁無動作。
4. （記錄面）W0 mapping 的行號引用建議後續維護時改為內容錨點式描述；本檢查唯讀不代改。

## 複核聲明

本次為 **READ-ONLY** 檢查：僅寫入本報告一檔；未修改任何頁面、glossary、README、w0-mapping；未 commit；檢查用暫存輸出（.agent-tmp/ 比對腳本與輸出、EN ref 快照）已清理（僅清本工單所建檔案，並行工單暫存未動）。EN blob 驗證為當前值，若上游 `docs/concepts/order_book.md` 後續變動，本報告的新鮮度結論即失效。機械驗證覆蓋：blob/ref/worktree 三方一致、code block 逐位元組、標題與 directive 對位、舊語義殘留掃描、term_gate/link_check 兩 corpus gate、外連 HTTP 200、W0 mapping 對照、crates/ 三點 API 取證；R5 十子項全部直接對 EN 原文複核（未引用 receipt 結論作為證據）。執行期 book 行為（Rust 套用亂序 delta 的實際序列推進）未實跑——屬測試套件範疇，本檢查以文檔對 EN 的一致性為界。
