# consistency 六維單檔檢查：events/index.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/index.md` | **評分**: 92/100

檢查基準：全文完整讀取（232 行，非 diff）；對照 EN 原文 `docs/concepts/events/index.md`（241 行）；W2a 變更形態以 `git diff b3fab0b184..55c0e82053 -- docs/concepts/events/index.md`（84 insertions／86 deletions）逐 hunk 核對、ZH 工作樹變更以 `git diff HEAD -- <zh>`（62 insertions／58 deletions）逐 hunk 核對；轉移表 17 列＋欄位矩陣 27 列＋共通欄位表 8 列逐 cell 程式比對（事件名/處理器名/狀態名/✓-圖樣）；5 個表格 CJK 顯示寬度對齊程式檢查（對本頁＋EN 對照組）；舊語義/舊句構/已刪內容殘留掃描 rg 機械執行（輸出重導檔案再讀）；跨頁對照對象相關節完整讀取——`orders/index.md`（狀態流圖＋到期後成交節）、`positions.md`（PositionAdjusted 調整節）、`events/order_fill_voided.md`（全文）、`order_denied.md`／`order_rejected.md`（拒絕/駁回分工）、`execution/index.md`（相關指南面）；事件語義對 crates/ 取證（engine 發布點、strategy 分派點、model 定義）。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `9d1f866157e608b32020556a4f697e583166197d`：`git hash-object docs/concepts/events/index.md` 實算 `9d1f866157e608b32020556a4f697e583166197d` 完全一致；`git ls-tree 55c0e82053` 該路徑 blob 同為 `9d1f86615…`——working tree＝對齊 ref＝宣稱 hash 三方一致；`git status docs/concepts/events/index.md` 乾淨（EN 零 drift，indexed identity 對比成立，非 HEAD-only）。
- W2a 變更形態屬實（EN diff 逐 hunk 核對，receipt `receipts/events-index.md` §1 逐節處置表與 diff 全數吻合）：handler 加粗、「僅運行期間派發」新段＋data actor 段頁內搬入、time events 兩 bullet 重構、`causation_id` 列新增、`:::tip Override on_order_event` 與 Event handling 節首總覽句刪除（ZH body 零殘留，僅譯註 229 行留變更記錄）、PositionAdjusted 包入 `:::warning`＋發布/不送達雙層語義、因果鏈刪 "key"、五步標籤改名＋步驟 4「三種方式之一」＋步驟 5 算例改寫、帳戶事件 via→through——全部落地。
- code block：2/2（mermaid×1、python×1，共 29 行對 29 行）與 EN **逐位元組相同**（awk 抽取 diff exit=0）。
- 舊語義殘留掃描：`rg '關鍵環節|key link|成交（fill）賣出|賣出 15'` 對本檔 0 命中（exit=1）；已刪 tip／總覽句掃描（`覆寫|Override|透過特定回呼`）僅譯註 229 行命中（變更記錄，屬宣示而非殘留）。工作樹無 U+2011／NBSP／零寬字元（掃描 0 命中）。
- 轉移表（工單 gate 標的）欄寬：**無單格溢出分隔線**（全欄 stripped 寬 ≤ separator），且 W2a diff 顯示 19 列全數重排（最長格「修正已知成交（fill），或對未知成交（fill）斷言終態」換格後全表加寬）；唯一殘差＝表頭列 col0 顯示寬 83 vs 其餘列 84（差 1 欄，見 🟢）。共通欄位表（新增 causation_id）重排後完全對齊。其餘三表（事件分類／部位事件／欄位矩陣）有溢出——與 HEAD 逐位元組比對確認為 **v1 既有、本輪未觸**（見 🟡）。

### R5 獨立對照（receipt §2 C 類重譯要點逐項複核，對 EN 自驗、未抄 receipt 結論）

| # | 要點 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | Time events | PASS | 兩 bullet 保持互斥分支：「若存在以同名註冊過的回呼（callback），則使用它。」（49 行）／「否則事件會交付給 `on_time_event`。」（50 行），未合併為條件附屬句；code 格式僅首句 `callback`（45 行），「若省略回呼（callback）：」（47 行）與 bullet 均為 prose 括注形——與譯註 230 行宣稱的分界一致；delivered→**交付**（50 行，全頁唯一用例）vs dispatch→**派發**（8、12、23、27、38、41 行）分工成立 |
| 2 | 轉移表 | PASS | 74 行「修正已知成交（fill），**或對未知成交（fill）**斷言終態」——for unknown fill 限定在場且語序正確；17/17 列事件名＋處理器名逐字相同、15 個純狀態格逐字相同（`Initialized -> Denied` 等）、3 個 previous status 格譯「先前狀態」（68-70 行）；狀態名為 `OrderStatus` enum 省略拼法——`python/nautilus_trader/model/__init__.pyi:8107` `class OrderStatus(Enum)`（INITIALIZED:8108、PENDING_UPDATE:8118、PARTIALLY_FILLED:8120）與譯註 227 行宣稱互證 |
| 3 | PositionAdjusted | PASS | 全否定雙保險：標題「永遠不會送達部位（position）處理器（handler）」（105 行）＋內文「`on_position_event` 與**任何**特定處理器（handler）都**不會收到**它」（106 行）；兩層並存——「`ExecutionEngine` 會**發布**它，但…不會**收到**」（106 行）；「基準貨幣（base / quote / cost currency）手續費」三詞組在場（106 行），與 glossary.md:201 條目逐字對齊 |
| 4 | 因果鏈 | PASS | 111 行「此即委託（order）管理與部位（position）追蹤之間的環節」無「關鍵」（EN 已刪 "key"，殘留掃描 0 命中）；舊 EN 引文 blockquote 殘留掃描（`key link`）0 命中；步驟 5 算例＝新語序「多頭 10 部位（position）遭遇一筆 15 的賣出」（151-152 行），數字 10/15 逐字，舊句構「成交（fill）賣出 15」0 命中 |
| 5 | 語義對碼取證 | PASS | 見下方「碼源取證」——發布層、不送達層、運行期間 gate、累計作廢數量四項敘述與 crates/ 一致 |

**碼源取證**（file:line 實引）：

- 發布層：`crates/execution/src/engine/mod.rs:4139-4152` `publish_position_events` 對所有 `PositionEvent`（含 `PositionEvent::PositionAdjusted(event)`，**4149 行**）取 strategy_id 後 `msgbus::publish_position_event(topic, &event)`——「ExecutionEngine 會發布它」屬實。
- 不送達層：`crates/trading/src/strategy/mod.rs:1491-1521` `handle_position_event`——1512-1514 行 `PositionOpened/Changed/Closed` 分派特定處理器；**1515-1517 行 `PositionEvent::PositionAdjusted(_) => { return; }`** 提前返回，跳過 1519 行 `self.on_position_event(event)`——「`on_position_event` 與任何特定處理器都不會收到」屬實（PositionAdjusted 無特定處理器分支，return 同時擋掉兩層）。
- 運行期間 gate：`crates/trading/src/strategy/mod.rs:1506-1509` `if state != ComponentState::Running { return; }`——27 行「僅在運行期間…啟動之前或停止之後抵達的事件不會被派發」屬實。
- 累計作廢數量＋終態斷言：`crates/model/src/events/order/fill_voided.rs:31-36` docstring——"Records that a **cumulative** fill quantity no longer has economic effect. The correction identity, **voided quantity**, and commission are **cumulative**…a non-reopened correction is an **authoritative terminal order void**"；`voided_qty` 欄位 66 行；Python 面 `python/nautilus_trader/model/__init__.pyi:4333` `class OrderFillVoided`（`voided_qty: Quantity`）——91 行「攜帶其累計作廢（void）數量」與 74 行「對未知成交（fill）斷言終態」（未套用＝non-rejected/non-applied correction 語境）皆與碼一致。

### 1. 自洽性 ✅

- **派發（dispatch）vs 交付（deliver）**：全頁分工零混用——dispatch 語境 6 處一律「派發」（8 導讀、12、23 節標題「處理器（handler）派發」、27、38、41），delivered 唯一語境（EN "the event is delivered to `on_time_event`"）譯「交付」（50）。EN 本輪正是把這兩個詞的分界寫清楚（time events 重構＋運行期間段），譯文同步收緊。
- **拒絕（denied）vs 駁回（rejected）**：本頁 body 對這對 glossary 刻意區分詞**零 prose 用例**——`Denied`/`Rejected` 僅以 enum 狀態名形態出現在轉移表（59、64 行），機械保留原文，無稀釋風險；事件專屬頁（order_denied.md:41、order_rejected.md:8）承擔該區分的 prose 面，介面分工清楚。
- **翻轉（flip）家族**：正文步驟標籤「部位（position）翻轉」（151 行）單一用名；譯註 228 行以「翻轉情境（flip case）」回指 glossary（glossary.md:391 已補「＝position flip，上游同義改稱」注記）——receipt §3 的 glossary 待辦已被吸收，譯註宣稱與 glossary 現狀一致。
- **貨幣三詞組**：頁內 4 處（106、177、181、213 行）一律用「基準貨幣（base / quote / cost currency）」三詞組家族形（含 quote→計價貨幣、cost→成本貨幣變體），與 glossary.md:201 條目同構，頁內零混用。
- **特定/彙總處理器**：25、33-34、40-41 行「特定處理器（handler）／彙總處理器（handler）」成對出現，加粗與 EN `**specific handler**`/`**aggregate handler**` 同步；106 行 warning 內「任何特定處理器（handler）」沿用同詞。
- 導讀（8 行）與 body 的一致性：四類總覽、派發順序＋運行期間＋data actor、轉移表＋共通欄位、因果鏈、欄位矩陣、帳戶收尾——逐項與實際節構對映，無超前/落後宣稱（微幅轉述見 🟢）。

### 2. 矛盾性 ✅

- 頁內無自相矛盾。需要甄別的一處並存：27 行「停止後抵達的事件不會被派發」vs 106 行「`ExecutionEngine` 會發布它（PositionAdjusted）」——發布（publish 到 MessageBus topic）與送達 strategy 處理器（dispatch）是兩層，碼源互證成立（engine/mod.rs:4149 發布；strategy/mod.rs:1515-1517 不送達），非矛盾而是 EN 本輪刻意寫明的雙層語義。
- 跨頁 orders/index.md：轉移表 15 個狀態格與該頁狀態流圖（ZH 80-136 行）逐邊相容——Initialized→Denied（110）/Initialized→Emulated/Emulated→Released/Released→Submitted/Submitted→Accepted/Rejected、Accepted→Triggered/PendingUpdate/PendingCancel/Expired/Filled、PartiallyFilled→Filled/Canceled、PendingUpdate→Accepted（＝previous status 的具體例）、PendingCancel→Canceled、Filled→Voided（fill correction）全數在圖；「PendingCancel/**Accepted** -> Canceled」（71 行）的 Accepted 起點邊未畫入流圖——EN 兩頁同構（EN orders/index.md:117-126 同缺），且兩頁各自宣稱非窮盡（本頁 54 行「主要轉移…還支援額外轉移」、orders 頁「上圖描繪主要轉換…驗證完整的轉換集合」），忠實鏡像、非譯文矛盾（登記 🟢 承襲項）。
- 跨頁 order_fill_voided.md：97 行「對維持開倉的被修正部位（position）發出 `PositionChanged`，對已平倉的發出 `PositionClosed`。僅涉及委託（order）的修正不會產生部位（position）事件」↔ 該頁 14 行「引擎會接著發布 `PositionChanged`（若它仍然開啟）或 `PositionClosed`（若它已關閉）。僅涉及委託（order）的成功修正不會產生部位（position）事件」——同義（該頁 EN 带 "successful" 限定故譯文多「成功」二字，各忠實其源）；「不會發出一筆反向成交（fill）」與該頁語義家族一致。
- 跨頁 positions.md：106 行 PositionAdjusted 定義（正常成交之外的数量/已實現 PnL 變動、`position.adjustments()`）↔ positions.md:134（「正常委託（order）成交（fill）之外的數量或損益（PnL）變動…以 `PositionAdjusted` 事件表示」）、:156（`position.adjustments()` 回傳清單）互證一致。
- 跨頁 execution/index.md 僅相關指南一條链接（551 行），無語義交疊面，零矛盾。

### 3. 順序 ✅

- EN 全部 6 個 H2 內容節 1:1 且順序一致：Event categories→事件分類（14）、Handler dispatch→處理器（handler）派發（23）、Order events→委託（order）事件（52）、Position events→部位（position）事件（93）、Account events→帳戶事件（205）、Related guides→相關指南（216）。
- H3 全同：Handler dispatch 下 Order/Position/Time events→委託（order）事件（31）／部位（position）事件（36）／時間事件（43）；Order events 下 Common Python order event fields→共通的 Python 委託（order）事件欄位（76）；Position events 下 From fill to position→從成交（fill）到部位（position）：因果鏈（109）→Position event fields→部位（position）事件欄位（156）→Tracing orders to positions→從委託（order）追溯部位（position）（190）。無跳級。
- `:::` directive 序列一致：EN 唯一 `:::warning[PositionAdjusted never reaches a position handler]`（116-121）↔ ZH `:::warning[PositionAdjusted 永遠不會送達部位（position）處理器（handler）]`（105-107），標題譯出、對齊 corpus admonition 慣例；已刪的 `:::tip` 兩側皆不在場。
- ZH 增設節位置與 sibling 頁模板一致：導讀（6）、正文（10）、譯註（224，倒數第二 H2）；相關指南 5 條 1:1（218-222）。五步驟清單次序＝EN（抵達→狀態→ID→生命週期→翻轉），譯註 229 行記錄的上游節併入（Event handling→Handler dispatch）在標題結構上屬實。

### 4. 自包含 ✅

- 本頁 37 條連結程式全驗：37/37 檔案存在、6 條帶錨點者（`actors.md#order-event-handling`、`orders/index.md#order-state-flow`、`positions.md#position-adjustments`、`events/index.md` 自引三錨點 `#common-python-order-event-fields`／`#position-event-fields`／`#from-fill-to-position-the-causal-chain`）錨點全部存在於 EN 目標頁標題集。
- 相對路徑全數解析：檔頭 `../../../glossary.md`、`../../../README.md` 實存；正文一律 `../../../../docs/concepts/...` EN 全路徑（17 個事件頁、actors、orders、positions、execution/index、strategies、architecture、account_state），譯註 226 行宣示的錨點連原文慣例貫徹——回連他頁的三個錨點（position_opened/changed/closed.md 導讀回指本頁 EN 錨點）經 inbound 掃描確認存在且可達。
- 對外 URL：本頁零條（無裸 URL、無損壞語法、無 `@` transclusion）；code block 自包含（usage 片段，無跨檔依賴）。
- corpus gate 獨立重跑：`link_check.py` 1821 links all resolve（exit=0）——涵蓋本頁 37 條與全 corpus。

### 5. 精準度 ✅

- **轉移表逐 cell**（程式比對）：17/17 列事件名＋處理器名逐字相同；15 個純狀態轉移格逐字相同、3 個 previous status 格＝「先前狀態」；2 個 prose 格（「建立或物化（materialize）委託（order）」「修正已知成交（fill），或對未知成交（fill）斷言終態」）語義等值且限定詞完整。
- **欄位矩陣**：27/27 列欄位名＋✓/- 圖樣與 EN 逐格相同（程式比對零差異）；打勾/橫線圖例（158 行）＝EN 兩句制（分號→句號同步拆句）。
- **共通欄位表**：8/8 列欄位名機械保留；`causation_id` 新列譯文「導致此事件的來源事件或回報（若已知）。」＝EN "Source event or report which caused this event, if known."，與 order_fill_voided.md 既有同欄位句式對齊（receipt 宣稱核實）。
- **數字算例**：步驟 5「多頭 10…一筆 15 的賣出」數字逐字；`ts_event`/`ts_init`「UNIX 時間戳（奈秒）」保留；矩陣 `duration`「持有時間（奈秒）」。
- 54 行 intro 兩句制（EN 分號→句號）同步；91 行 `venue_order_id`、`account_id`、`reconciliation`、`last_qty`、`last_px`、`trade_id`、`commission` 全部機械保留；97 行「有效成交（fill）歷史」「反向成交（fill）」＝EN "effective fill history"/"opposite fill"。
- 帳戶事件節（207-214）：venue（交易場所）透過執行客戶端、`calculate_account_state`、餘額/保證金/帳戶類型/基準貨幣四要素、`Portfolio` 內部訂閱——逐項與 EN 222-232 等值，via→through 語義無感。
- 譯註六條宣稱逐條核實成立（226 錨點連原文＋inbound 回連、227 enum 省略拼法＝pyi:8107 互證、228 glossary 登錄狀態＝glossary.md:200-202/391 現狀、229 上游搬移/刪除記錄＝EN diff 屬實、230 callback 分界＝time events 段屬實、231 無 import 範例＝code block 屬實）。無發現需要修正的譯註歸屬錯置（對照 positions.md 報告的同類問題，本頁不存在）。

### 6. Signal/Noise ✅

- High Signal 充分：運行期間派發邊界、data actor 不暴露 order 事件回呼（訊號替代路徑）、time events 同名回呼回退機制、OrderFillVoided 雙語義（修正已知／斷言未知終態）、PositionAdjusted 發布但不送達的雙層契約、因果鏈五步＋翻轉拆分、欄位矩陣的 ✓/- 生命週期遞進——皆為不可從 API 簽名直接推得的行為契約。
- 導讀一段完成本頁定位，W2a 已同步補入「僅運行期間派發＋data actor 不接收」；譯註六條皆為可稽核的裁決紀錄（錨點規則、enum 保留、glossary 狀態、上游變更、callback 分界、import 查證——231 行宣稱屬實）。
- Low Noise 控制良好：表格欄位名/enum/處理器名全機械保留；code block 為 EN 逐字鏡像（diff exit=0）；無重複解釋、無 v1 殘留句構。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（表格欄寬） | 99-103、160-188、16-21 | 三個表格單格溢出分隔線（CJK 顯示寬度）：部位事件表 col0 資料格 73 vs 分隔線 46（101-103 行，全路徑連結格）、col1 一格 50 vs 48（102 行）；欄位矩陣 col4 說明格 73-78 vs 分隔線 44（177、181 行）；事件分類表 col1 一格 47 vs 46（18 行）＋col0 多列寬 20 vs 21。與 HEAD 逐位元組比對確認為 **v1 既有債（本輪未觸、非 W2a 引入）**；markdown 渲染不受影響，但違反 corpus 自身的「最長格換格後全表重排、無單格溢出」標準（receipt #7 要點③），未來 page-wide 欄寬 gate 會絆倒。 |
| 🟢 | 自洽（表格欄寬） | 56 | 轉移表表頭列 col0 顯示寬 83 vs 其餘列 84（差 1 欄）——本輪全表重排的殘差，無溢出，純表頭 padding 差 1。 |
| 🟢 | 自洽（頁內） | 8 vs 29 | 導讀「Python data actor 不**接收**委託（order）事件」vs 正文「不**公開**委託（order）事件回呼（callback）或原始訊息匯流排」——後果層轉述（不暴露回呼⇒收不到），語義正確、措辭層級不同；EN 僅有 body 句，導讀為 zh 增值文本。 |
| 🟢 | 自洽（跨頁） | 106、177、181、213（vs positions.md:9） | 貨幣三詞組括注跨頁變體：本頁一律「基準貨幣（base / quote / cost currency）」家族形，positions.md 導讀用單詞形「基準貨幣（base currency）」——glossary.md:201 條目為三詞組形；屬 corpus 層家族調和項（與 positions.md 報告「穿越零軸/零軸穿越」同類），非本頁缺陷。 |
| 🟢 | 精準（承襲 EN） | 71（vs orders/index.md 狀態流圖） | 「PendingCancel/**Accepted** -> Canceled」的 Accepted 起點邊未出現在 orders/index.md 流圖（兩頁各自宣稱非窮盡）——EN 兩頁同構（EN orders/index.md:117-126 同缺），譯文忠實鏡像；登記為 EN 上游流圖補邊建議，譯者不動。 |

### 改善建議

1. （🟡 應修，可交 doc-health/格式工單）三表欄寬重排：99-103 表 col0/col1 以全路徑連結格重排（分隔線加寬至 ≥75）、160-188 表 col4 以 177/181 最長格（78）重排、16-21 表 col1 加寬至 47 並統一 col0 padding——機械可做（最長格定欄寬＋全表重鋪），不涉任何文字變更；建議與 56 行表頭 1 欄殘差一併重排。
2. （🟢 可選）8 行導讀措辭對齊 body 層級（「不公開委託（order）事件回呼」），消除後果層轉述差。
3. （🟢 登記）貨幣括注家族形（三詞組 vs 單詞）登記 corpus 層調和項；71 行 Accepted→Canceled 邊移交 EN 上游流圖補邊建議；本頁不動。

### 結論

六維全數通過（精準度乾淨）；無 🔴、1 🟡（v1 既有表格欄寬債，非本輪引入）、4 🟢。工單四項機械驗證全過：EN blob 三方一致（宣稱＝working tree＝ref 55c0e82053）且 EN 檔乾淨零 drift；code block 2/2 逐位元組相同；三組舊語義殘留掃描全零命中；轉移表（gate 標的）無溢出且 19 列全表重排屬實（僅表頭 1 欄 padding 殘差）。R5 五項全 PASS——time events 互斥 bullet＋callback 分界＋交付/派發分工、轉移表 unknown-fill 限定＋enum 機械保留、PositionAdjusted 雙層語義（發布/不送達，與 crates/engine/mod.rs:4149＋trading/strategy/mod.rs:1515-1517 碼源一致）、因果鏈刪「關鍵」＋新算例語序、fill_voided.rs:31-36 累計作廢語義互證；「僅運行期間派發」另獲 strategy/mod.rs:1506-1509 獨立碼證。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
