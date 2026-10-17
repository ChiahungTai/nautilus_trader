# Receipt：concepts/message_bus.md（W2a 批次四單頁對帳）

> 工單：docs-zh 對帳——單頁 message_bus（W2a 批次四）· 2026-10-17
> 基準：檔頭舊「最後對齊 `77ca77bd8d`」→ 新 `55c0e82053`；EN diff `77ca77bd8d..55c0e82053 -- docs/concepts/message_bus.md` = 223+/116−（與派工 ≈223+/116− 相符）
> 譯文：`ai-analysis/docs-zh/concepts/message_bus.md` · 檔頭 `最後對齊 55c0e82053 · EN blob: 32a33b9c8c50d92336608e97d4b0e40a0524b774`（＝`git rev-parse 55c0e82053:docs/concepts/message_bus.md`）

## 1. 逐節分類→處置表

| EN 節（@55c0e82053） | 分類 | 處置 |
|---|---|---|
| 導言（# Message Bus、messaging patterns、三類訊息） | A | via→through 措辭；譯文「透過」語義已同，照舊 |
| ## Topic hierarchy | A | 段落重排：範例句（`data.pipeline.book.deltas.XCME.ESZ24`）上移入首段、「長請求…」獨立成第二段；機械套用，語義不變 |
| ## Message integrity | A | 「欄位不得變更」加粗（**其欄位就不得被變更**）；blockquote EN echo 更新（every→each） |
| ## Data and signal publishing | **C** | API 面變更：`DataActor`＋`Strategy`→＋`ExecutionAlgorithm`（從寧：API/參數） |
| ## Python topic messaging（新節，取代 ## Direct access） | **C** | 整節重譯：`publish_message`／`subscribe_topic`／`unsubscribe_topic`、萬用字元 `*`／`?` 可跨點、同步遞送、優先順序 `[0, 4294967295]`、例外矩陣（`RuntimeError`×5 場景／`ValueError`／`TypeError`／`OverflowError`）、訂閱歸屬與生命週期（stop 保留／reset·銷毀釋放／失敗銷毀保留至退役清理）。舊「直接存取」節為本頁內被 EN 改寫吸收（部分語義反轉：Python 不再只有自訂資料＋訊號兩路），非跨頁搬移、無待分流 |
| ## Messaging styles（導言＋風格表） | **C** | 「三種」→「四種」；表格新增 Python object 列（EN 表序第三列）；列內錨點連結改指 EN 原文路徑＋錨點（譯文標題中文、GitHub 式錨點不匹配，同 networking／logging 慣例；本頁 :440 既有同款連結） |
| ### Rust MessageBus publish/subscribe to topics | A | `low‑level`→`low-level` 連字符正規化（僅 blockquote echo 需更新）；don't→do not |
| ### Custom data publish/subscribe（效益 bullet 所在小節） | **C** | 「**正確的事件排序**…至關重要」→「**事件時間戳**…用於在回測期間排序輸入」＋新增否定句「發布本身不會對訊息排序」（從寧：否定詞） |
| ### Signal publish/subscribe | A＋B | A：Easy API integration→API integration、considerations 斷句重排；B：新增 :::warning「訊號回呼（callback）重入（reentry）」（同步重入（synchronous reentry）＋未定義行為（undefined behavior）＋「釋放快取借用不使重入安全」） |
| ### Summary and decision guide（決策指南表） | B | 新增一列「行程內任意 Python 物件／元件主題（topic）方法／應用程式主題（topic）與 callable」（EN 表序第三列） |
| ## External egress and ingress：BusMessage wire record＋外部生產者規則 | **C** | 新增 `payload_kind` 欄位 bullet（控制/執行/對帳（reconciliation）payload 帶 `typed`）；生產者規則改 bullet 清單＋新增規則「缺 `payload_kind` 判別時同名型別視為自訂資料」（從寧：條件/預設值） |
| ## External egress and ingress：ingress 段 | **C** | 「必須先註冊」→「**一般的**內部重新發布要求註冊」（條件弱化，為串流處理器讓路）；新增 `LiveNode::add_stream_processor` 段（Rust/Python 名、註冊順序、先於串流註冊檢查、Python mapping 多 `payload_type` 欄位、錯誤停後續＋略過內部重新發布） |
| envelope（信封（envelope））段 | A | 三個長句改 bullet（正規輸出／型別匹配／Payload）；語義不變；MessagePack 句獨立成段 |
| MPSC 段 | A | 主詞明示為訊息匯流排（message bus）（"the message bus sends"） |
| typed publications 清單（JSON/MessagePack＋SBE 兩塊） | **C** | `depth-10 snapshots`→`variable-depth snapshots`（可變深度快照（depth snapshot），兩處清單）；散文改 bullet 分組；SBE 加「只」（forwards **only**）＋九項 bullet；新增段「`external_streams` 非空時才轉送訂閱/交易/執行大量狀態（mass status）命令與四類回報；未配置時留在本地」（從寧：條件/清單逐項） |
| ## Configuration（導言＋Rust code） | —（無 diff） | 譯文照舊 |
| ### Backing config | **C** | 段落重排（Redis ingress 恢復語義段移至節尾）；Python「目前是 `RedisMessageBusConfig`」→「**唯一支援的**內建後備儲存（backing）配置」（限制語義強化）；恢復語義由 prose＋blockquote echo 改 :::warning（echo 刪除） |
| ### Encoding | A | every→each（譯文「每個」已同）、刪 "currently"（譯文刪「目前」） |
| ### Timestamp formatting | —（無 diff） | 譯文照舊 |
| ### Message stream keys（導言＋選項段） | A | every→each、句子重排；`stream_per_topic` 語義不變 |
| #### Instance ID／Streams prefix／Stream per topic | A | 改命令式（設 `use_instance_id=True`…／設 `stream_per_topic=True`…）；語義不變 |
| ### Types filtering | A＋B | A：導言重寫（「你可以把某些型別排除」）；B：新增句「自訂 payload 與固定型別化 payload 共用的名稱，會把兩者一併排除」 |
| ### Stream auto-trimming | A | 長句拆兩句；譯文原有「用…用…」已同形，照舊 |
| ## External streams（:::tip→:::info、範例導言、生產者段） | A | :::tip→:::info＋兩段式內容（因外部串流供應訂閱資料）；範例導言與生產者段措辭重排；mermaid／消費者節無 diff |
| ## Related guides | —（無 diff） | 譯文照舊 |
|（zh 專屬）導讀 | — | 重寫：三種→四種訊息風格、Python 端「暴露後三者的門面（facade）方法（皆不暴露 `self.msgbus`）」、後半加入串流處理器（stream processor） |
|（zh 專屬）譯註 | — | 4→5 條：首條改寫（舊「只有自訂資料與訊號兩條路」已被新節推翻）；新增 `events.` 根子樹對照條（本頁 `events.order.S-001` vs live 頁 `events.system.*`——回應派工對照要求）；資料庫後備恢復語義條改指 :::warning |

統計（節級）：**C 類 8**（Data and signal publishing／Python topic messaging／Messaging styles／Custom data 效益小節／wire record＋生產者規則／ingress 段／typed publications 清單／Backing config）、A＋B 2（Signal／Types filtering）、B 1（決策指南表列）、A 12、無 diff 照舊 3＋zh 專屬 2；舊「直接存取」節＝EN 本頁內改寫吸收（併入 Python topic messaging 的 C 處置），非移往他頁。

## 2. C 類重譯要點（每節最易錯三件事）

1. **Data and signal publishing**：① `ExecutionAlgorithm` 不得漏（三類元件齊）；② `publish_data`／`publish_signal` 簽名逐字不變；③「不把原始匯流排暴露給 Python」語義保留。
2. **Python topic messaging**：① 優先順序範圍 `[0, 4294967295]` 逐字（`OverflowError` 邊界）；② 例外矩陣四種例外各自觸發條件不可互換（`RuntimeError`＝註冊前/銷毀後/外部執行緒/釋放中/匯流排不可用或被替換、`ValueError`＝主題與樣式、`TypeError`＝非 callable、`OverflowError`＝範圍外）；③ 生命週期細節：stop 保留訂閱、成功 reset·銷毀釋放、**失敗**銷毀保留至退役清理成功、「已選中回呼在該次發布期間退訂仍可能執行」。
3. **Messaging styles**：① 三→四；② 新列位置＝訊號之後、Rust 之前（EN 表序）；③ 錨點連結指 EN 原文路徑（中文標題錨點不匹配，同頁 :440 既有慣例）。
4. **Custom data 效益**：① 舊譯「對回測準確性至關重要」語義已刪，殘留即錯譯；② 新增否定「發布本身不會對訊息排序」不可漏；③ `ts_event`／`ts_init` 碼 token 保留。
5. **wire record＋生產者規則**：① `payload_kind` 僅對「控制/執行/對帳（reconciliation）且固定型別名也可能識別自訂 payload」帶 `typed`，不是所有訊息都有；② `topic` 不能含 `*`／`?` 條件保留；③ 缺 `payload_kind` 時接收端把同名型別**視為自訂資料**（判別方向不可顛倒）。
6. **ingress＋串流處理器**：① 「**一般的**內部重新發布」條件限定——處理器先於串流註冊檢查執行，內部重新發布停用時處理器仍收到；② Python mapping 是**多一個** `payload_type` 欄位（新增方向）；③ 處理器錯誤的兩個後果：停後續處理器＋略過該訊息的內部重新發布。
7. **typed publications**：① depth-10→variable-depth 兩處清單都要改（漏任一即錯）；② SBE 清單帶「只」（only）且九項 bullet 與 JSON 清單分組不同（greeks 家族分組不同）；③ 命令/回報轉送以 `external_streams` 非空為條件、未配置時「留在本地」。
8. **Backing config**：① 段落順序重排（ingress 恢復語義移節尾）；② Python「唯一支援的內建後備配置」是限制語義，舊譯「目前是」過弱；③ 恢復語義 prose+blockquote→:::warning（blockquote echo 隨 EN 移除而刪）。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

| 術語 | 譯名 | 備註 |
|---|---|---|
| Python topic messaging | Python 主題（topic）訊息 | 新節標題＋導讀；B 詞「主題（topic）」已括注 |
| stream processor | 串流處理器（stream processor） | 導讀＋ingress 段兩處括注；adapters.md「串流處理器（handler）」為 handler 語境、非同詞 |
| variable-depth snapshot | 可變深度快照（depth snapshot） | 取代 depth-10；depth snapshot 詞對（B）沿用不改 |
| payload_kind | 保留原文（wire 欄位名） | 機械規則（碼 token） |
| execution mass-status | 執行大量狀態（mass status） | reconciliation.md 既有先例，非本頁新創（列此備查） |
| bound method | 綁定方法 | 自然化未括注；建議 glossary 評估收錄（Python 語境） |
| no-op | no-op 保留原文 | rust.md 先例 |

## 4. 待分流清單

**無**。本頁 EN 側唯一整節消失＝「## Direct access」，其內容被同位置的「## Python topic messaging」改寫吸收（"Python 不暴露 `self.msgbus`" 的語義由新節第二段承接），非移往他頁；舊譯隨 EN 同步刪除，無「### 待分流」小節遺留。

## 5. 未涵蓋變更

**零**。EN@55c0e82053 全部 40 個文件標題（1 個 `#`、9 個 `##`、11 個 `###`、19 個 `####`；`grep -E "^#{1,4} "` 另撈 5 行 code block 內 `#` 註解，EN/zh 兩側同為 45 列且逐列對應）皆已譯出（zh 另加導讀／正文／譯註三個 corpus 慣例節）；code block 逐位元組 diff（awk fence 抽取）exit 0——207 行全同（含 Python RiskObserver／訊號範例／JSON 信封／Rust 配置×2／mermaid）；inline backtick token 集合 diff EN-only = 0（zh-only 皆為檔頭 hash 與 zh 專屬節）。topic 字串逐字核對：`data.book.deltas.XCME.ESZ24`／`data.pipeline.book.deltas.XCME.ESZ24`／`data.response`／`data.quotes.BINANCE.BTCUSDT`／`events.order.S-001`／`app.risk.limit(.eu)` 全部保留。與 live.md `events.system.*` 慣例對照：本頁 `events.order.S-001`（委託（order）事件）與 live 頁 `events.system.QueueStateChanged.*`／`events.system.SocketStateChanged.*`（系統狀態事件）同屬 `events.` 根之不同子樹，無衝突，已寫入譯註供讀者對照。派工單提及的 "switchboard" 未出現於 EN 本頁@ref（rg 0 命中），無可對帳內容。

## 6. 驗證輸出節錄（2026-10-17）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1794 link(s) all resolve`，exit=0（改版後單跑三次計數一致）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → 首跑 exit=1：3 findings——**本頁 2**（「同步重入」裸用於訊號 warning、「門面」裸用於導讀）＋greeks.md 1（並行工單頁面）；修復（`同步重入（synchronous reentry）`、`門面（facade）方法`）後重跑 → exit=1：2 findings——**本頁 0**，餘 event_sourcing.md＋greeks.md 各 1（皆並行工單頁面）。**本頁 0 findings 達成**（硬要求）。收尾再跑 → `[OK] term_gate: 291 strict B-pairs, 0 bare occurrences`，exit=0（corpus 全綠——並行工單於期間修復其頁面 findings）。
- 結構核對：`grep -E "^#{1,4} "` EN@ref vs zh——45 標題 1:1 對應＋zh 3 慣例節；code fence 逐位元組 diff exit=0（207 行全同）；backtick token 集合 diff EN-only=0。
- 殘留複驗：`rg -c "depth-10|三種主要|三行表格|目前是"` → 0 命中；`直接存取` 僅餘 1 命中＝Rust 節 "Direct message-bus access is for native components" 對應句（EN@ref 仍在，正確保留）。
- 硬 gate `--drift --en-ref 55c0e82053` 未跑（工作樹 dirty——fail-closed 為設計行為）；提交後由主 session 統一驗。

## 7. 並行變更聲明

工作期間 working tree 另有（均非本工單觸碰）：`ai-analysis/docs-zh/concepts/event_sourcing.md`、`greeks.md`、`portfolio.md`、`developer_guide/environment_setup.md` 修改（並行 W2a 批次四工單產物）。gate 計數解讀：term_gate 中途重跑的 2 findings 全屬並行頁面（event_sourcing「對帳」、greeks「隱含波動率」），並於本工單收尾前被並行工單修復（末跑 corpus 0 findings）；本頁隔離判定＝各次 findings 清單均無 message_bus.md 條目；link_check 1794 全綠為 corpus 總值（含並行頁面貢獻的連結）。

## 8. 模板反饋

- term_gate 無單頁過濾參數：並行批次下「本頁 0 findings」只能人工比對輸出行歸因——建議支援 `--path` 過濾，讓單頁工單機械自證。
- C 類從寧認定把「表格加一列＋計數詞」「清單改 bullet＋加一句」逼成節級 C：本頁 8 個 C 中 3 個實際變更 <3 行，分類保守但重譯成本可控，維持現制即可，僅供後續批次校準參考。
- 派工單頁域描述出現 EN@ref 不存在的 "switchboard"——建議派工前以 `rg` 快查頁域關鍵詞，避免 worker 空查。
