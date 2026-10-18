# consistency 六維單檔檢查：actors.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/actors.md` | **評分**: 96/100

檢查基準：全文完整讀取（497 行，非 diff）；對照 EN 原文 `docs/concepts/actors.md`（526 行）；W2a 變更形態以 `git diff HEAD` 機械確認（working tree 102 insertions／59 deletions，ZH 檔為未 commit 狀態）；10 個 code block 以腳本逐位元組比對 EN（10/10 相同）；工單四項重點的跨頁對照對象（`ai-analysis/docs-zh/concepts/strategies.md` 1001 行、`ai-analysis/docs-zh/concepts/live.md` 462 行）相關節完整讀取，EN 對應節（`docs/concepts/live.md` 522-545 endpoint reconnect、`docs/concepts/strategies.md` lifecycle/calendar timers/order management）同步對照；對外連結 5 條 EN 錨點與 inbound 回指 5 條逐條解析；殘留掃描（交付／depth10）rg 機械執行。檢查日期：2026-10-17。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `a57a6537b6b5eb4c376a735ebfd4380e1ba3b6f2`：`git hash-object docs/concepts/actors.md` 實算完全一致；`git diff 55c0e82053 HEAD -- docs/concepts/actors.md` 為空——對齊 commit 以來 EN 零 drift，freshness 宣稱準確。
- wave-plan 對帳：`git diff --numstat 77ca77bd8d 55c0e82053 -- docs/concepts/actors.md` 實算 `135 / 77`，與 wave-plan 底冊「135 | 77 | 212」逐字吻合。
- W2a 變更形態屬實（diff 逐項核對）：譯註 bullet 1 六項宣稱全數命中——`subscribe_book_depth10()`→`subscribe_book_depth()`（表格列更名）、config 範例兩處加 `*,` 與 `super().__init__()`、Rust 簽名 `subscribe_queue_state(None, Some(50))`／`subscribe_socket_state(None, None, Some(50))`／對應 unsubscribe 的 `None` 佔位、系統存取表新增 `publish_message()` 與 `subscribe_topic()`／`unsubscribe_topic()` 兩列、`set_timer_zoned()` 連結至 strategies 頁日曆計時器一節。
- 殘留掃描：「交付」全文 1 命中＝譯註收斂說明句（488 行，歷史記述非使用）；「depth10」全文 1 命中＝譯註更名記載（487 行）。正文均 0 殘留。
- code block：10/10（python×4、rust tab×3、python tab×3 含基礎範例 26 行／mermaid 11 行／計時器 49 行／queue rust 28 行／queue py 17 行／socket rust 27 行／socket py 16 行／重連 rust 13 行／重連 py 9 行／請求訂閱範例 35 行）與 EN **逐位元組相同**。

### 1. 自洽性 ✅（工單重點 2、4 過關）

- **Queue/Socket 過濾語彙自洽（工單重點 2）**：兩個 `#### 過濾與遞送` 節平行結構——priority 段兩節逐字相同（「數值較高者先執行」粗體對應 EN `**Higher values run first.**`；第二次訂閱不變更 priority、先退訂再訂閱）；「重疊的訂閱對每個相符事件都會各自呼叫回呼（callback）」兩節逐字相同（253、321 行，對應 EN 263/339 重複句）。省略＝全部語義兩節一致且各自忠實 EN：queue「省略 `channel` 會訂閱所有受監控的 channel」（251 行，EN 260）↔ socket「每個省略的過濾器會匹配該欄位的所有值」（318 行，EN 335）。字面（literal）匹配僅 socket 節有（319 行「包括點號與萬用字元」，EN 336）——正確：queue 過濾器是 enum channel 無字面匹配議題，EN 亦僅 socket 有此 bullet。退訂同一性規則平行：「**同一個 channel**」（252 行）↔「**相同的過濾器**」（320 行），對應 EN "the same channel"/"the same filters"；「省略只會移除未過濾的訂閱」兩節同構。與 live.md:365 互證不矛盾：live 節解釋主題（topic）元件對 `[A-Za-z0-9_-]` 以外位元組百分號編碼、故標籤中點號與萬用字元不影響主題比對——actors 節的「過濾值按標籤字面匹配」作用於標籤層而非主題層，兩者互補（一個講訂閱過濾、一個講發布路由），語義同向。
- **delivery 收斂全頁一致（工單重點 4）**：正文 7 處 deliver/delivery 全譯「遞送」——遞送行為（162，EN "delivery behavior"）、過濾與遞送×2（245、312，EN "Filters and delivery"）、遞送順序×2（247、314，EN "delivery order"）、遞送使用型別化匯流排×2（259、331，EN "Delivery uses the typed in-process message bus"）——零「交付」殘留；code block 內 EN 註解 `# Deliver subscribed updates to on_bar()`（EN 495）依翻譯 parity 慣例保留原文，正確。dispatch 譯「派發」（259 平均派發時間、381 分開派發）與 live 頁（live.md:343 平均派發時間）及 execution 家族一致，譯註（488 行）宣稱屬實。
- 系統存取表 14 列與 EN 14 列逐列對應且順序一致（含 EN 原文將 `reconnect_socket()` 插在 subscribe 與 unsubscribe 列之間的排列，忠實鏡像）；表列「狀態變化」用語四處（182-188 行）與節標題、正文（259、331 行）貫穿一致。
- 導讀預告與實際節構逐項對映：keyword-only 配置模式→25-27 行；`set_timer_zoned()` 日曆計時器→162 行；Python 物件主題訊息→180-181、190 行；channel／client 與端點過濾→245-255、312-321 行；單一 socket 端點重連→333 行起；兩條派發路徑→379 行起。
- 生命週期表內部自洽：`on_resume()`「在停止或降級後正在恢復」（99 行）與 mermaid 兩條 `resume()` 邊（`STOPPED --> RUNNING`、`DEGRADED --> RUNNING`）互證；`on_reset()` 的「hook 成功後，actor 會釋放保留的資料訂閱」（100 行）是 91 行通則（「actor 只在該處理器（handler）成功後才會抵達目標狀態」）的具體應用，非重複矛盾。

### 2. 矛盾性 ✅（工單重點 1、3 過關）

- **Lifecycle 表 ↔ strategies.md 無矛盾（工單重點 1）**：strategies.md 不含自己的狀態表或 stateDiagram——其導讀明文「`Strategy` 建立在 `DataActor` 之上——訂閱、請求與回呼（callback）等基底行為見 actors.md」（strategies.md:9），生命週期語彙單一源即本頁。兩頁共用 hook 名集合一致（on_start／on_stop／on_resume／on_reset／on_degrade／on_fault／on_dispose；strategies.md:85-91 另列 on_save／on_load 屬 Strategy 專屬擴充，非衝突）；strategies.md:79「生命週期狀態變化會觸發這些處理器（handler）」與本頁 93 行「覆寫這些方法以掛接生命週期事件」語義同向；strategies.md:81-82 對 on_start（初始化、訂閱資料）／on_stop（清理、退訂）的建議與本頁表列「在此訂閱資料」／「在此清理 actor 擁有的資源」一致；strategies.md:72 的 `RUNNING` 狀態名與本頁 mermaid 狀態名（byte-identical 於 EN）一致。本版表列措辭自「正在啟動」改為「執行其啟動過渡」（transition）後，strategies.md 無任何使用舊措辭的殘留（rg 掃描無「正在啟動／正在停止」競爭語彙）。
- **重連兩小節 ↔ live.md 無矛盾（工單重點 3）**：核心語彙逐項對齊——`fire-and-observe（送出後觀察）` 兩頁逐字相同（actors:366 ↔ live:410；括注譯法由 live.md:460 譯註登記為家族慣例）；「通過本地驗證並已入列」「確認（acknowledgment）」「kernel」用語相同；DISCONNECTED→CONNECTED 序列句「傳輸進入重連模式時的」兩頁逐字相同（actors:371 ↔ live:415）；kernel 拒絕清單六項（未知 client、不支援的 client、未知或語義不明的端點、重複請求、正在斷線的傳輸、已關閉的傳輸）兩頁逐項相同；「不影響其他端點」同。差異處均可溯源於 EN 源差異：fire-and-observe 註 actors 版多「請求」二字（EN actors:391 "the kernel accepted the request" vs EN live:531 "kernel acceptance"）；`SocketState.CONNECTED` 註「訂閱重播或 adapter 就緒」（actors:328，EN "subscription replay, or adapter readiness"）vs live「訂閱重放或 adapter 恢復已完成」（live:377，EN "subscription replay, or adapter recovery has completed"）——EN 兩源本身用詞不同，ZH 各自忠實。同步失敗 bullet（376 行）僅 actors 有＝EN 結構（EN live 端點重連節無此 bullet，以「端點標籤只使用識別字元」句代替），分工互補非矛盾。
- 頁內無自相矛盾：`SocketState.CONNECTED`＝傳輸可用性而非就緒（327-329 註記）與 觀察恢復 以 `CONNECTED` 作為恢復完成觀測點（372 行）不衝突——後者是觀測訊號、前者提醒其語義邊界，同為 EN 原文的並存結構；`reconnect_socket()`「無須重啟其資料或執行客戶端」（335 行）與 live.md:407「引擎只叫用該傳輸的重連 handle，不會呼叫其所屬 DataClient 或 ExecutionClient 的斷線與連線生命週期」互證一致。

### 3. 順序 ✅

- EN 全部 8 個 H2 內容節在本頁 1:1 存在且順序一致：Basic Python example→基礎 Python 範例（23）、Actor configuration and IDs→Actor 配置與 ID（57）、Lifecycle→生命週期（74）、Timers and alerts→計時器與警示（105）、System access→系統存取（169）、Data handling and callbacks→資料處理與回呼（379）、Order event handling→委託（order）事件處理（481）、Related guides→相關指南（493）。
- H3/H4 層級與順序全同：系統存取下 Queue pressure state→佇列壓力狀態（192；H4 依序 Filters and delivery→過濾與遞送 245、Queue event contents→佇列事件內容 257）、Socket transport state→Socket 傳輸狀態（261；H4 312、323）、Reconnect a socket endpoint→重連 socket 端點（333；H4 Observe recovery→觀察恢復 363、Request failures→請求失敗 374）；資料處理下 Request responses and subscriptions→請求回應與訂閱（383）、Callback handlers→回呼（callback）處理器（400）、Request and subscription example→請求與訂閱範例（434）。無跳級。
- ZH 增設節位置與 sibling 頁模板一致：導讀（7）、正文（11）、譯註（485，倒數第二 H2）；`:::` directive 4 組（info 68／note 327／note 365／tip 477）與 EN 4 組（62/347/389/510）逐一對應、開閉成對。
- W2a 重排屬 EN 隨動：socket 事件內容節句序調整（端點標籤句前移、CONNECTED 註記獨立為 directive）、fire-and-observe 由 blockquote 轉 `:::note`、重連節拆出兩個 H4——與 EN 387-407 新結構同構。

### 4. 自包含 ✅

- 對外連結 5 條 EN 錨點全數存在：`strategies.md#calendar-timers`→EN strategies:345 `#### Calendar timers`；`strategies.md#order-management`→EN strategies:162 `#### Order management`；`message_bus.md#python-topic-messaging`→EN message_bus:67；`live.md#queue-pressure-monitoring`→EN live:366；`live.md#socket-transport-state`→EN live:451。檔頭 `../../glossary.md`／`../../README.md` 存在；相關指南 data/ 群指向 `docs/concepts/data/`（實存）。
- inbound 回指 5 條全部可用且無孤兒：events/index.md:29、217→`actors.md#order-event-handling`（EN:515 實標題）；strategies.md:148→`#callback-handlers`（EN:431）；strategies.md:330→`#timers-and-alerts`（EN:105）；live.md:355→`#queue-pressure-state`（EN:197）。
- 譯註宣稱逐條屬實：bullet 1 六項隨版更新＝diff 機械核對（見第 0 節）；bullet 2 delivery 收斂＝rg 掃描零殘留；bullet 3 語義分工（live 頁兩節承載觸發／清除、adapter、連線邊緣細節）＝本頁 259、331 行連結目標實存且語義互補（見第 1、2 節）；bullet 4 頂層 import＝code block 逐位元組比對自動成立（10/10 範例皆 `nautilus_trader.common`／`.model`／`.config` 頂層路徑）；bullet 5 `DataActorNative` 限界＝68-72 行 `:::info Rust 實作` 同義複述。
- `SystemChannel`（249 行）與 `ClientId`（316 行）的 import 位置宣稱與 live.md:355（`nautilus_trader.common` 公開 SystemChannel 等）互證一致。

### 5. 精準度 ✅

- 語義對 EN 零偏離抽查：生命週期表 7 列措辭與 EN 95-103 逐列等值（含 `on_reset()` 新增的 hook-success 釋放語義、`on_start()`/`on_stop()` 的 transition 措辭）；socket 事件內容句序重排後與 EN 343-350 等值（DISCONNECTED 句、端點標籤句、CONNECTED directive 位置全同）；請求失敗兩 bullet 與 EN 402-407 等值（同步失敗的 ASCII 字母、數字、`.`、`-`、`_` 字元集逐字）；「取得」→「接收」的 W2a 微調（388、396 行）跟隨 EN "Received through"。
- 語義跨頁互證：佇列事件內容欄位清單（trader ID、runner channel、佇列條件、條件狀態、佇列深度、平均派發時間、事件 ID、時間戳，259 行）與 live.md:353 型別化遞送節的欄位敘述逐項一致；「遞送使用型別化的行程內訊息匯流排…沒有對外的 wire 表現形式」（259、331 行）與 live.md:355、403（「發布／遞送保持在行程內的型別化訊息匯流排上…沒有 wire 表示」）同義，兩頁對同一機制的敘述無偏離。
- 範例可達性：code block 與 EN 逐位元組相同（翻譯 parity），API 名（`subscribe_queue_state`／`subscribe_socket_state`／`reconnect_socket` 等）與系統存取表、正文、live.md 三方一致。
- 對齊宣稱見第 0 節。

### 6. Signal/Noise ✅

- High Signal 充分：導讀一段完成本頁定位（配置模式→生命週期→計時器含 calendar timer→系統存取含三類訊息出口→佇列／socket 訂閱含過濾→重連→兩條派發路徑）且與實際節構逐項對映；W2a 更新的過濾語義（省略＝全部、字面匹配含點號與萬用字元、退訂同一性、重疊訂閱各自回呼）是不可從 API 簽名推得的行為契約，全數保留；fire-and-observe 的acknowledgment 邊界與 CONNECTED≠就緒的語義警示為 live 交易安全相關的高價值內容。
- 譯註五條皆高價值：隨版更新清單（可稽核的變更索引）、delivery/dispatch 譯名裁決紀錄、與 live 頁的語義分工邊界、v1 import 查證紀錄、`DataActorNative` 限界——無流水帳。
- Low Noise 控制良好：表格逐欄譯且欄位名／API 名／enum 保留原文；code block 為 EN 逐字鏡像；EN 引言 blockquote（63-66 行）為 docs-zh 成文慣例（normative 語句標記，message_bus/live 報告同款認定）。
- 引用語法：全部 `[描述](path)` 形，無裸 URL、無損壞語法。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | S-N（頁內） | 192 | H3 標題「佇列壓力（queue pressure）狀態（queue pressure state）」雙重括注——"queue pressure" 已在第一括注出現，第二括注重複；sibling H3「Socket 傳輸狀態（socket transport state）」（261 行）為單括注式，頁內標題格式不一致。v1 既有（W2a 未觸及此行），非斷鏈（inbound 連結指向 EN 頁錨點，不受影響）。 |
| 🟢 | 自洽（跨頁） | 377（vs live.md:420） | kernel 拒絕句動詞／名詞跨頁分歧：本頁「不會**發出** socket 狀態**變化**」vs live.md「不**發布** socket 狀態**變更**」——兩頁 EN 源均為 "emit no socket state change"。各自頁內一致（本頁通篇「狀態變化」、live 節內通篇「發布」），語義無衝突，屬家族層修辭待調和項。 |
| 🟢 | 自洽（跨頁） | 328（vs live.md:377、418） | "subscription replay" 跨頁分歧：本頁「訂閱重播」vs live 頁「訂閱重放」。EN 兩源同詞（subscription replay），ZH 各自單譯；同族還有「adapter 就緒」vs「adapter 恢復已完成」（此項 EN 源本身不同：readiness vs recovery，各自忠實）。 |
| 🟢 | 自洽（跨頁） | 372、325（vs live.md:416、372） | 字級差異：本頁「傳輸恢復**後**」vs live「傳輸恢復**之後**」（兩頁 EN 同為 "after transport recovery"，本頁逐字鏡像 EN 的 1./1. 編號、live 正規化為 1./2.，渲染結果相同）；「作用中傳輸」vs live「活躍傳輸」（EN：an active transport / Active transport，各自忠實）。 |

### 改善建議
1. （🟢 可選）192 行 H3 標題去重：改為「佇列壓力（queue pressure）狀態」或「佇列壓力狀態（queue pressure state）」擇一，與 261 行 socket H3 單括注式對齊；改動時同步 live.md:355 的連結顯示文字（顯示文字可不帶第二括注，連結目標為 EN 錨點不受影響）。
2. （🟢 可選）「訂閱重播／重放」「發出／發布＋變化／變更」登記為 glossary 層家族調和項（與 message_bus 報告的 delivery 條目裁決同批處理），避免逐頁零修；未裁決前現狀無語義風險。

### 結論
六維全數通過；無 🔴、無 🟡、4 個 🟢（1 個頁內 S-N＋3 個跨頁字級調和項，後者多數可溯源於 EN 兩源自身的用詞差異）。工單四項重點全數過關：(1) 生命週期表與 strategies.md 語彙一致——strategies.md 無競爭狀態表且明文委派本頁，共用 hook 名、`RUNNING` 狀態名、on_start/on_stop 建議語義零衝突；(2) Queue/Socket 過濾語義自洽——省略＝全部、字面匹配（僅 socket）、退訂同一性、重疊訂閱規則兩節平行一致，且與 live.md 百分號編碼說明互補不矛盾；(3) 重連兩小節與 live.md 語彙一致——fire-and-observe 註記、DISCONNECTED→CONNECTED 序列、kernel 拒絕清單逐字對齊，差異處皆 EN 源差異的忠實鏡像；(4) delivery 全頁收斂「遞送」零殘留，dispatch「派發」與 live/execution 家族一致。機械基礎紮實：EN blob 宣稱實算一致零 drift、wave-plan 底冊 135/77 逐字吻合、10/10 code block 逐位元組相同、對外 5 錨點＋inbound 5 回指全數解析、譯註六項變更宣稱全由 diff 證實。可過 gate。
