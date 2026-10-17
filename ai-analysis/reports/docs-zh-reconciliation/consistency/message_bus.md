# consistency 六維單檔檢查：message_bus.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/message_bus.md` | **評分**: 94/100

檢查基準：全文完整讀取（619 行，非 diff）；對照 EN 原文 `docs/concepts/message_bus.md`（731 行）；W2a 變更形態以 `git diff HEAD` 機械確認（working tree 124 insertions／35 deletions，ZH 檔為未 commit 狀態）；13 個 code block 以腳本逐位元組比對 EN；新節（Python 主題訊息）的 API 簽名、例外矩陣、訂閱身份匹配與優先順序語義逐項對照 Rust 原始碼（`crates/common/src/python/msgbus.rs`、`crates/common/src/msgbus/message.rs`、`switchboard.rs`）；topic 字串、wire record 欄位與 `payload_kind` 判別語義原始碼實證；連結與錨點（含 inbound 回指）逐條解析；殘留掃描（depth-10／三種主要／直接存取節引用）rg 機械執行。檢查日期：2026-10-17。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `32a33b9c8c50d92336608e97d4b0e40a0524b774`：`git hash-object docs/concepts/message_bus.md` 實算完全一致；`git diff 55c0e82053 HEAD -- docs/concepts/message_bus.md` 為空——對齊 commit 以來 EN 零 drift，freshness 宣稱準確。
- wave-plan 對帳：`git diff --numstat 77ca77bd8d 55c0e82053 -- docs/concepts/message_bus.md` 實算 `223 / 116`，與 wave-plan 底冊「223 | 116 | 339」逐字吻合。
- W2a 變更形態屬實：diff 顯示舊 `## 直接存取` 節整節移除、新 `## Python 主題（topic）訊息` 節（65-110 行，45 行）加入；訊息風格表由 3 行增為 4 行（新增 Python 物件列）、決策指南表由 3 行增為 4 行；導讀「三種…只暴露後兩者」改「四種…暴露後三者」；譯註「兩條受支援路徑／三行表格」改「三條／四行」——所有計數宣稱與實際表格行數一致。
- 殘留掃描：`rg -in "depth.10|depth_10|10.level|前十|十層|固定深度|fixed.depth"` 對 ZH 檔 0 命中；diff 可見兩處舊譯「depth-10 深度快照」已改「可變深度快照（depth snapshot）」對應 EN "variable-depth snapshots"。`三種主要`／`三行表格` 舊字串 0 殘留。

### 1. 自洽性 ⚠️（1 個 🟡、1 個 🟢）

- 四例外矩陣（110 行）自洽且原始碼實證：`RuntimeError` 五場景——runtime 註冊前／成功銷毀後／外部執行緒／正在釋放訂閱／已註冊匯流排不可用或被替換——逐一對應 `active_bus()`（msgbus.rs:949-968）的四個分支（`clearing` 釋放中、registered Weak 升級失敗＝不可用、`try_get_message_bus` 失敗＝本執行緒無 runtime bus、`!Rc::ptr_eq`＝被替換）；`ValueError` 對應 `MStr::<Topic>::topic`／`pattern_checked` 經 `to_pyvalue_err`（msgbus.rs:845/869/907）；`TypeError` 對應 `CallableIdentity::new`（非 callable）；`OverflowError` 對應 `priority: u32` 參數（範圍 `[0, 4294967295]`＝u32 上界，正確）。
- 訂閱生命週期自洽且與原始碼互證：重複訂閱 no-op＝msgbus.rs:873-880（pattern＋identity 相等即返回）；綁定方法以接收者＋函式匹配＝`CallableIdentity { receiver, function }` 結構（msgbus.rs:972-976）；取消僅移除確切 pattern＋callable＝msgbus.rs:911-921；「已入選回呼仍可能執行」＝unsubscribe_topic 文檔註解原文（msgbus.rs:899-900 "A callback already snapshotted by a synchronous publication may still run"）。停止保留／重置銷毀釋放／失敗銷毀保留至退役清理（108 行）與 EN 129-132 逐句等值（EN-parity 驗證；scope 接線在 data_actor.rs:3160 屬實，未逐行追 dispose 路徑）。
- 節內呼應一致：`priority=10` 範例在合法範圍內；發布例 `app.risk.limit` 落在訂閱樣式 `app.risk.*` 內且與「萬用字元可跨點號」例 `app.risk.limit.eu` 同族；「不經複製、字串轉換或序列化」（91 行）與 publish_message 文檔註解（msgbus.rs:835-839）同義。
- 計數貫穿一致：導讀「四種訊息風格…暴露後三者」↔ 風格表 4 行 ↔ 決策指南 4 行 ↔ 譯註「三條受支援路徑（主題訊息、自訂資料、訊號）／四行表格」（609 行）；「後三者」的指稱對象（Python 物件主題訊息、自訂資料、訊號）與 Rust `MessageBus` 不屬 Python 公開面（131 行）三方互證。
- 🟡-1（頁內慣例分歧）：EN 同頁錨點在 122 行（新增）與 526 行（v1 既有）譯為「原文路徑＋錨點」（`../../../docs/concepts/message_bus.md#python-topic-messaging`、`#external-egress-and-ingress`），但 91 行（W2a 新增）譯為 ZH 頁內錨點 `[訊息完整性](#訊息完整性)`——同一頁對同一類 EN 內部連結採兩種處理。networking.md:445 譯註明文此情境慣例為改指原文路徑（logging/event_sourcing 同款），live.md 則反例採 ZH 錨點（2 處，其 consistency 報告驗證可解析）；兩種形式在 GitHub 均可解析，非斷鏈，屬頁內一致性缺陷。
- 🟢-1（術語）：delivery 一詞同頁分歧——34 行「交付」（EN "responses are **delivered** through response handlers"，v1 既有行）vs 97/99 行「遞送」（EN "**Delivery** is synchronous"，W2a 新增）。execution 家族頁已收斂「遞送」（live.md 報告），glossary 尚無 delivery 條目裁決；34 行非 W2a 殘留、無譯註宣稱被打破。

### 2. 矛盾性 ✅

- 訊號重入 warning（233-235 行，「同步重入造成未定義行為」）與主題訊息重入但書（99 行，「這個遞送模型並不會讓重新進入變得安全」）互補不衝突——前者是訊號路徑的強警告、後者是通則性但書，語義同向。
- `payload_kind` 三處互證不矛盾：wire record 條目（304 行）＋生產者規則（313 行「缺少判別欄位→視為自訂資料」）＋型別過濾（505 行「自訂與固定型別化共用名稱一併排除」）共用「同名二義需判別」概念；原始碼 message.rs:38 文檔註解（`{"typed":"<name>"}` so they remain distinct from custom payloads with the same name）與 561 行測試實證。
- 編碼規則內部自洽：預設 `encoding` 必須 JSON/MessagePack（451 行）↔ SBE/Cap'n Proto 僅 `encoding_market_data` ↔ `encoding_builtin="sbe"/"capnp"` 驗證失敗 ↔ Redis 快取僅 JSON/MessagePack（453 行）↔ SBE 轉送清單僅內建市場資料（377-389 行）四方一致，與 EN 533-541 同構。
- 串流鍵結構（468 行）↔ 預設選項推導（471 行 `trader-{trader_id}:{streams_prefix}`）↔ 生產者範例三前綴全 false 得純 `"binance"` 鍵（552-559 行）↔ `stream_per_topic` 附註主題（473 行）無一矛盾。
- 出口順序宣稱一致：先派發給行程內訂閱者再序列化（300 行）與同步遞送模型（97 行）不衝突；入口不回轉送（320 行）與處理器先於內部重新發布檢查（322 行）語義相容。

### 3. 順序 ✅

- EN 全部 10 個 H2 內容節在本頁 1:1 存在且順序一致：Topic hierarchy→主題（topic）階層（26）、Message integrity→訊息完整性（36）、Data and signal publishing→資料與訊號發布（54）、Python topic messaging→Python 主題（topic）訊息（65）、Messaging styles→訊息風格（112；H3 依序 Rust MessageBus 127／自訂資料 151／訊號 211／總結與決策指南 281，與 EN 156/180/243/317 同序）、External egress and ingress→外部出口與入口（292）、Configuration→配置（391；H3 依序後備儲存 422／編碼 440／時間戳格式 459／訊息串流鍵 463（H4×5：trader 前綴 477／trader ID 481／執行個體 ID 485／streams 前綴 489／每主題一串流 493）／型別過濾 501／串流自動修剪 514）、External streams→外部串流（524；範例配置 546，生產者 550／消費者 578）、Related guides→相關指南（615）。層級無跳級；訊號 warning directive 位置（注意事項與快速總覽之間）與 EN 267-271 同位。
- corpus 模板節（導讀 6、正文 10、譯註 607）位置與 sibling 頁一致；新節 `## Python 主題（topic）訊息` 插入位置＝EN 第 5 節原位，與導讀敘述順序（完整性→發布→主題訊息→風格→外部）對映。
- `:::` directive 6 組（233 warning／296 info／436 warning／455 tip／497 info／540 info）與 EN 6 組（267/335/512/543/597/650）逐一對應、開閉成對。

### 4. 自包含 ✅

- 連結目標全數存在：EN message_bus.md 自連結、architecture／actors／custom_data EN 頁；`custom_data.md#registration-architecture`→EN:154 實標題 `## Registration architecture` 解析；檔頭 `../../glossary.md`／`../../README.md` 存在。
- 錨點解析：ZH 頁內 `#訊息完整性`→36 行實標題；EN 錨點 `#python-topic-messaging`→EN:67、`#external-egress-and-ingress`→EN:328 均達。
- inbound 回指全部可用且無孤兒：data/index.md:39→`#topic-hierarchy`（EN:19）、overview.md:68→`#encoding`（EN:519）、design_principles.md:8、16→`#message-integrity`（EN:35）均對應 EN 現存實標題；全 ai-analysis 樹無任何指向舊節 `#direct-access` 或「直接存取」節的引用——message_bus.md 剩餘 1 處「直接存取」（137 行）＝EN:166 "Direct message-bus access is for native components" 對應句，正確保留（receipt 78 行已記載同一判定）；其餘「直接存取」命中（greeks/data-index/rust 頁）皆為不同語境的概念用法，非節引用。
- 譯註宣稱逐條屬實：bullet 3 的 live 頁 `events.system.QueueStateChanged.*`／`SocketStateChanged.*`（live.md:353/361 實存，switchboard.rs:254/277 原始碼實證）；bullet 5 的 v2 import 宣稱＝code block 與 EN 逐位元組相同（含 `nautilus_trader.core.datetime` 現行路徑）自動成立。
- 範例可達性：`publish_message`／`subscribe_topic`／`unsubscribe_topic` 三方法在 `.pyi` stubs（trading/__init__.pyi:473、992；common/__init__.pyi:1081）與 Rust 暴露（crates/common/src/python/msgbus.rs:844/862/906）俱在。

### 5. 精準度 ✅

- 13 個 code block 與 EN **逐位元組相同**（腳本機械比對：python 簽名 2 行、RiskObserver 9 行、publish_message 1 行、GreeksData 33 行、訊號 39 行、JSON 信封 15 行、register 3 行、rust config 22 行、串流鍵 text 1 行、types_filter 4 行、mermaid 9 行、生產者 21 行、消費者 22 行）。
- topic 字串逐字與原始碼一致：`data.response`（switchboard.rs:163 字面值）、`data.pipeline.` 族（switchboard.rs:537、crates/data/src/engine/mod.rs:1315 文檔註解同詞）、`data.book.deltas.XCME.ESZ24`（switchboard.rs 測試字串）；`data.quotes.BINANCE.BTCUSDT`／`events.order.S-001` 與 EN 逐字同形。
- API 語義原始碼實證：publish 用 `MStr::<Topic>::topic`（具體主題）、subscribe 用 `MStr::<Pattern>::pattern_checked`（樣式）——typestate 分離印證 89 行「發布要求具體主題…訂閱樣式接受 `*`／`?`」的設計宣稱；同步遞送／巢狀發布／例外記錄不中斷＝publish_message 文檔註解（msgbus.rs:835-839）。
- 語義對 EN 零偏離抽查：`payload_kind` 條目（304）與生產者規則（313）對 EN 346-347/357-358 語義等值；stream processor 段（322）對 EN 370-374 等值（含 `payload_type` 附加欄位、出錯停止後續、跳過內部重新發布）；信封三要點（346-348）＝EN 400-404 重排為 bullet 但無增刪。
- 對齊宣稱見第 0 節。
- 觀察（非本頁缺陷，EN 源同構）：出口欄位清單用 `type`（303 行）、入口 brace 用 `BusMessage { topic, payload_type, encoding, payload }`（320 行）——`type` vs `payload_type` 的不對稱是 EN 原文自身的呈現差異，ZH 忠實鏡像；留供上游 EN 釐清。

### 6. Signal/Noise ✅

- High Signal 充分：導讀一段完成本頁定位（三類訊息→四種風格含「Python 端暴露後三者」的關鍵界線→外部出口入口含串流處理器→配置面）且預告與實際節構逐項對映（W2a 更新即時同步）；譯註五條皆高價值——三條受支援路徑的計數演進、雙命名空間語義防混用、`events.` 子樹分工（跨頁證據已驗）、Redis 恢復語義與 crash-only 原則呼應、v1 import 查證紀錄。
- 新節本身就是 High Signal 密集區：四例外矩陣、訂閱身份匹配規則（綁定方法 vs 物件身分、`__eq__`/`__repr__` 不執行）、生命週期階梯（停止保留→重置銷毀釋放→失敗銷毀保留至退役清理）、重入但書——皆為不可從 API 簽名推得的行為契約。
- Low Noise 控制良好：表格逐欄譯且欄位名／config 鍵／enum 保留原文；code block 為 EN 逐字鏡像（翻譯 parity 要求）；三處 EN 引言 blockquote（42-44、133、317-318）為 docs-zh 成文慣例（normative 語句標記，live.md 報告同款認定）。
- 引用語法：全部 `[描述](path)` 形，無裸 URL、無損壞語法。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（頁內） | 91（vs 122、526） | EN 同頁錨點處理慣例分歧：本頁既有連結（526，v1）與 W2a 新增的風格表連結（122）採「原文路徑＋EN 錨點」，但同批新增的 91 行 `[訊息完整性](#訊息完整性)` 採 ZH 頁內錨點。兩者皆可解析（GitHub CJK 錨點有效），非斷鏈；但 networking.md:445 譯註明文的 corpus 慣例是前者（logging/event_sourcing 同款），live.md 是後者反例——頁內應擇一統一。 |
| 🟢 | 自洽（術語） | 34（vs 97、99） | delivery 同頁分歧：「交付」（EN "delivered"，v1 既有）vs「遞送」（EN "Delivery"，W2a 新增）。非 W2a 殘留、無宣稱被打破；execution 家族已收斂「遞送」，供 glossary 裁決後同步。 |
| 🟢 | 精準（可讀性） | 304 | `payload_kind` 條目句構拗口（「對控制、執行與對帳 payload，其固定型別名稱也可能識別自訂 payload——此欄位帶有值 `typed`」）；語義可還原且與 313 行規則、原始碼（message.rs:38）一致，但 EN "present with the value" 的欄位存在性語義被弱化。可選改寫如：「`payload_kind`：對於固定型別名稱也可能識別自訂 payload 的控制、執行與對帳（reconciliation）payload，此欄位存在且值為 `typed`」。 |

### 改善建議
1. （🟡 應修）91 行錨點擇一統一：順本頁既有慣例改為 `[訊息完整性](../../../docs/concepts/message_bus.md#message-integrity)`（同 122/526 行式），或全頁三處改 ZH 頁內錨點並在譯註記明（比照 live.md）；二選一皆可，重點是頁內單一慣例。
2. （🟢 可選）304 行依上式改寫以還原「present」語義。
3. （🟢 可選）34 行「交付」是否隨 execution 家族收斂為「遞送」，登記待 glossary 裁決後跨頁一次處理，避免逐頁零修。

### 結論
六維中五維通過、自洽一個 🟡＋一個 🟢、精準一個 🟢；無 🔴。工單四項重點全數過關：(1) 四例外矩陣（RuntimeError×5 場景／ValueError／TypeError／OverflowError）與訂閱生命週期不僅頁內自洽，且與 `crates/common/src/python/msgbus.rs` 原始碼逐項互證（`active_bus` 分支、`CallableIdentity`、u32 優先順序、快照回呼但書）；(2) 風格表三→四與導讀「四種…後三者」、決策指南 4 行、譯註「三條路徑／四行表格」計數貫穿一致；(3) `payload_kind`/`typed` 在 wire record 條目、生產者規則、型別過濾三處互證且與 message.rs:38 原始碼語義吻合；(4) depth-10→可變深度快照殘留 0（rg 機械掃描）。機械基礎紮實：EN blob 宣稱實算一致零 drift、13/13 code block 逐位元組相同、inbound 錨點與舊節孤兒檢查乾淨。可過 gate，建議先修 🟡-1（單行連結改寫）。
