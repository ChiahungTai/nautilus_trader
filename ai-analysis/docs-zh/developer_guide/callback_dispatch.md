# 回呼派發合約（Callback Dispatch Contract）

> 原文：[docs/developer_guide/callback_dispatch.md](../../../docs/developer_guide/callback_dispatch.md) · 最後對齊 `55c0e82053` · EN blob: `8dc99cea1fef417167741603c3ea844499ac3a52`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是佇列化（queued）actor 與 strategy 回呼（callback）的規格頁：定義遞送的所有權（ownership）歸屬、順序與有界進展要求；給出排空（drain）邊界設計（回測／live 各邊界的整合、釋放與啟用證據）；再深入私有派發原語（發布與受理、根（root）與預算、失敗清理）、儲存上限與後端相容性。詞彙與 [Actor](../../../docs/concepts/actors.md) 頁對照：該頁的「處理器（handler）」指資料到達時被叫用的方法（請求回應 vs 訂閱更新兩條派發路徑），本頁則規範這些回呼（callback）何時、以什麼順序、在哪些邊界上被遞送——兩頁共用派發（dispatch）／遞送（delivery）同一套語彙。政策面的「為什麼」見[設計原則](../../../docs/developer_guide/design_principles.md#queued-callback-dispatch-requirements)，實作覆蓋現況見 [runtime 符合規範（conformance）合約](../../../docs/developer_guide/runtime_conformance.md)。

## 正文

本頁定義佇列化 actor 與 strategy 回呼（callback）的所有權（ownership）、順序與進展要求。[設計原則](../../../docs/developer_guide/design_principles.md#queued-callback-dispatch-requirements)說明政策面。

:::info 佇列遞送尚未啟用
這些要求是佇列化 actor 與 strategy 回呼（callback）遞送的設計約束，不是對既有同步派發路徑的保證。支援在同步路徑上重入訊息匯流排（message bus），並不會啟用佇列化的 actor 或 strategy 回呼（callback）。
:::

依目的閱讀本頁：

- **規格合約**：[排序](../../../docs/developer_guide/callback_dispatch.md#ordering-and-reentrancy)、可觀察狀態、有界進展與[排空邊界設計](../../../docs/developer_guide/callback_dispatch.md#drain-boundary-design)定義啟用的要求。
- **現行實作**：[實作限制](../../../docs/developer_guide/callback_dispatch.md#implementation-limits)與 [runtime 整合](../../../docs/developer_guide/callback_dispatch.md#runtime-integration)區分既有機制與啟用缺口。[runtime 符合規範（conformance）合約](../../../docs/developer_guide/runtime_conformance.md)把原始碼與代表性檢查對應起來。
- **私有實作細節**：[私有派發原語](../../../docs/developer_guide/callback_dispatch.md#private-dispatch-primitives)、命令傳輸與儲存計量，描述機制如何強制這些要求。

失敗訊息與矯正動作見[重入與派發診斷](../../../docs/developer_guide/callback_dispatch.md#reentrancy-and-dispatch-diagnostics)。

## 回呼序列實例

這個例子示範佇列合約。production 的標準（canonical）回呼（callback）仍維持同步。假設事件 A 有兩個符合資格的收件者——strategy S1 與 S2——事件 B 的收件者是 S3。沒有無關的待決工作，且每個排空邊界上所有必要的存取都可用。

```text
發布 A
  |  在同步訂閱者執行前預留發布序號
  |  受理 S1(A)、建立根 R；同一根之下受理 S2(A)
  v
回呼佇列: [ S1(A) | S2(A) ]                               根 R
  |
  |  外層 runtime 借用結束
  v
安全邊界: 排空回呼
  |
  +-- S1(A) 運行                                          根 R
  |     |
  |     +-- 發布 B --> 在 S2(A) 之後排入 S3(B)             根 R
  |     |                （不遞迴叫用 S3）
  |     |
  |     +-- 送出 C -----> 命令傳輸保留 C                   根 R
  |                      （擁有者執行緒；情境獲保留）
  |
  +-- S2(A) 運行                                          根 R
  |
  +-- S3(B) 運行                                          根 R

回呼順序: S1(A) --> S2(A) --> S3(B)，橫跨有界排空趟次亦然
預算:     三次完成遞送計入 R，
          橫跨有界排空趟次亦然

runtime 處理 C 時（時點取決於該 runtime）:
  還原 R --> 處理 C --> 任何衍生的回呼保住 R
                      並依發布／受理順序排隊
  C 本身不消耗回呼遞送預算
```

巢狀發布 B 排在 A 的待決收件者之後。回呼（callback）與命令都保住根（root）R。

上述回呼（callback）順序並未指定 C 相對於 S2(A) 與 S3(B) 的執行時點；[回測結算與 live 排程](../../../docs/developer_guide/callback_dispatch.md#runtime-integration)決定回呼（callback）趟次之間的命令處理。C 或其他保留的後代持有 R 期間，R 持續存活；讓出不會重置其預算。從外來執行緒或無關 task 送出，不會自動繼承 R。

## 術語

| 術語 | 意義 |
| ---- | ---- |
| 發布（Publication） | 一次事件發布，其序號（ordinal）在同步訂閱者工作之前預留。 |
| 受理（Admission） | 在構建捕獲（capture）之前，預留回呼（callback）計數、已知儲存與其在佇列中的位置。 |
| 槽位（Slot） | 一個有序佇列條目，無論已預留、就緒或已取消。 |
| 捕獲（Capture） | 為回呼（callback）或呼叫保留的擁有值。 |
| 根（Root） | 由後代工作共享的因果所有權（ownership）與累計遞送帳務。沒有回滾。 |
| 保留工作（Retained work） | 讓其根（root）在當前呼叫或排空之外繼續存活的排隊或暫停工作。 |
| 排空（Drain） | 對回呼（callback）槽位（slot）依序進行的一趟有界處理。 |
| 安全邊界（Safe boundary） | runtime 掌管的時點：外層借用已結束、允許叫用回呼（callback）。 |

## 實作限制

| 面向 | 已實作 | 限制 |
| ---- | ------ | ---- |
| actor 遞送 | 私有的有序遞送原語 | 佇列 actor 與 strategy 遞送未啟用 |
| [根（root）傳播](../../../docs/developer_guide/callback_dispatch.md#callback-roots-and-budgets) | 因果根貫穿保留工作與命令／事件 channel | 擁有者執行緒譜系（ancestry）。獨立的排程觸發 |
| [排空安全](../../../docs/developer_guide/callback_dispatch.md#draining-and-progress) | 回測與 live 執行迴圈（running loop）邊界 | live 生命週期整合與啟用尚未完成 |
| [進展預算](../../../docs/developer_guide/callback_dispatch.md#callback-roots-and-budgets) | 每根（root）計入已完成的回呼（callback）遞送 | 不約束回呼（callback）持續時間或僅命令的迴圈 |
| [記憶體帳務](../../../docs/developer_guide/callback_dispatch.md#storage-limits) | 保留單位與已知儲存上限 | 不是行程總記憶體上限。無使用者配置 |
| [失敗處理](../../../docs/developer_guide/callback_dispatch.md#failure-cleanup) | unwind 還原與受防護的清理（teardown） | 致命（fatal）錯誤停止所有根（root）。不回滾已完成的效應 |
| [存取與後端](../../../docs/developer_guide/callback_dispatch.md#backend-compatibility) | 私有的受檢存取 guard | 未受檢存取，以及 native／Python／動態後端間的一致性（parity），都在保證之外 |
| [可觀察狀態](../../../docs/developer_guide/callback_dispatch.md#maintenance-and-observable-state) | 同步的快取與門面（facade）效應 | 當前快取狀態，不是事件時間點快照 |

## 排序與重入

:::tip 什麼是重入（reentrancy）？
重入（reentrancy）指程式碼在前一次呼叫返回之前再次被進入。例如訊息匯流排（message bus）訂閱者又發布另一則訊息，使原始發布尚未完成就發生巢狀遞送。這可以發生在單一執行緒上，不需要平行執行。
:::

在單一 runtime 執行緒內，標準（canonical）的 actor 與 strategy 回呼（callback）必須跨元件與主題（topic）保住發布順序。此規則對閒置與活躍元件一視同仁。巢狀發布不得超越較早發布的待決遞送——包括該較早發布的所有收件者。獨立節點之間沒有共享的全域順序保證。

回呼（callback）需要對其元件的獨占存取，以及一個外層可變 runtime 借用已結束的遞送邊界。native 與 Python 元件必須遵循同一套順序合約。

### 裸 Python 訂閱者

裸 Python 的[主題（topic）訊息](../../../docs/concepts/message_bus.md)會把原始物件同步遞送給已訂閱的 callable，巢狀發布期間亦然。它與標準（canonical）自訂資料訂閱共享 runtime 匯流排與主題（topic）空間。佇列順序要求適用於標準回呼（callback）；裸 callable 維持同步。來自裸 callable 的巢狀發布，仍必須保住待決標準遞送的發布順序。

## 維護與可觀察狀態

元件維護隨每個排隊事件執行，在該事件的作者回呼（callback）**之前**。包括：

- 指標更新。
- 計時器清理。
- 連動委託（contingency order）處理。

作者回呼（callback）被抑制時，維護仍保有其適用的生命週期規則。維護發出的事件進入同一套有序派發機制。

### 快取狀態與資格

引擎[快取](../../../docs/concepts/architecture.md#cache)變動與直接的門面（facade）效應維持同步。回呼（callback）觀察到的是**當前快取狀態**；有序遞送並不提供事件時間點的快取快照。不可變的事件 payload 記錄了該事件，而快取可能已反映後續變更。把指標更新與事件遞送放在一起，保住了它們相對於對應回呼（callback）的順序。

例如，引擎可以套用委託（order）更新 E1、排入其回呼（callback），並在該回呼（callback）排空前套用 E2。E1 的回呼（callback）收到的是 E1 的不可變 payload，但快取查找可能回傳 E2 之後的委託（order）狀態。關於 E1 的事實用 payload，當前 runtime 狀態用快取。

作者回呼（callback）在**事件到達與遞送**兩個時點都要求資格。停止、重置或退役不得把舊回呼（callback）帶進新的註冊或[生命週期](../../../docs/concepts/actors.md#lifecycle)世代。

## 有界進展

排空（drain）依序處理排隊的回呼（callback），在許可時嘗試遞送。待決回呼（callback）參與 runtime 的排空條件。live 執行使用有界排空批次，並在批次之間讓出。回測在推進模擬時間之前完成待決工作。失控（runaway）的回呼（callback）鏈會產生明確故障。

佇列溢位會記錄致命（fatal）錯誤，並在安全邊界（safe boundary）上中止執行。它既不得靜默丟棄回呼（callback），也不得在某操作同步效應進行到一半時中斷它。已完成的效應不因回呼（callback）派發而回滾。

## 排空邊界設計

runtime 整合必須把回呼（callback）排空集中在少數幾個明確的所有權（ownership）邊界上。**排空（drain）排程由 runtime 掌管**；個別的派發與沖刷（flush）方法不得各自再取得一套排空政策。這讓借用釋放、回呼（callback）順序與失敗處理集中在少數幾處，並限制重複的排空呼叫、async 傳播與錯誤配線。

每個邊界必須指明：

- 哪些元件、引擎與快取借用已結束。
- 接下來可以運行哪些回呼（callback）。
- 由哪條既有生命週期路徑處理失敗。

關閉與所有權（ownership）清理保留在該生命週期擁有者之下。回呼（callback）派發不得引入平行的生命週期或恢復狀態機。失敗時：停止後續派發、保留錯誤，並依清理合約要求的順序釋放保留的所有權（ownership）。

使用滿足順序、進展與所有權（ownership）要求的最小邊界集合。把排空往外移，只有在保住這些要求時才有效。以確切的回呼（callback）序列測試驗證邊界位置，包括跨有界排空趟次的延續。僅減少排空點本身並不確立正確性。在同步核心與回測（backtesting）中，確定性的回呼（callback）順序仍是一項必要的啟用準則（activation criterion）。

### 排程與所有權邊界

讓 `actor::drain_callbacks(budget)` 保持為共同操作：它處理一個有界批次，並回傳是否還有回呼（callback）、或派發是否失敗。回測結算與 live 排程掌管圍繞該操作的重複。偏好這些小的 runtime 專屬迴圈，而不是帶 runtime 模式、生命週期狀態或政策物件的共享排程器。只有在能去除重複且不添加這些機制時，才再共用更多程式碼。

下表把既有整合與所有權（ownership）規則，與佇列回呼（callback）啟用所需的證據分開。最後一欄陳述的是測試要求，不是已完成的驗證。

| 執行環境與邊界 | 既有整合 | 保留所有權（ownership）與釋放 | 必要的啟用證據 |
| -------------- | -------- | ---------------- | -------------- |
| 回測啟動 | 結算資料命令與回呼（callback）。交易命令保持排隊 | 啟動引擎借用先於結算結束 | 第一個輸入之前的啟動回呼（callback）序列。交易命令保持排隊 |
| 回測事件結算 | 引擎工作與每個計時器處理器（handler）之後執行 `drain_command_queues` | 外層引擎與 venue 借用先於結算結束 | 回呼（callback）產生的命令在下一個計時器或時間推進之前結算 |
| 回測正常停止 | 結算到期工作、停止 trader、結算停止產生的命令，再停止引擎 | trader 與引擎借用先於回呼（callback）遞送結束 | 確切的停止產生命令與回呼（callback）序列 |
| 回測失敗與清理（teardown） | abort 清理與受防護的回呼（callback）清除 | 擁有的同步工作先釋放，捕獲（capture）才被清除 | fatal abort 的丟棄，以及外部根（root）仍在時的拒絕 |
| live 啟動 | 成功啟動後的第一次執行迴圈（running loop）排空 | 連線與大量狀態（mass status）future 持有引擎借用，直到完成或取消 | 金融商品（instrument）先於執行連線。native 與 Python 回呼（callback）在外層借用結束後運行 |
| live 事件結算 | 有界執行迴圈趟次，含讓出與停止檢查 | 同步的事件處理器（handler）借用在下一次排空之前結束 | 確切回呼（callback）序列、批次延續、停止資格，以及不變的僅 channel 排程 |
| live 報告請求 | 序列化報告家族。命令使用共用 client 存取。金融商品（instrument）更新遞延 | 共用 client 借用跨越迴圈迭代，在遞延金融商品（instrument）沖刷（flush）之前結束 | 讓報告保持待決的同時驅動真實回呼（callback）路徑。證明存取安全與後續進展 |
| live 正常停止 | 殘餘期限與最終緩衝派發。standalone（獨立執行）runner 保留 channel | 報告 future 先於遞延金融商品（instrument）沖刷與 client 斷線 drop | 待決報告的完成、逾時與關閉取消都保住順序 |
| live 致命（fatal）失敗與銷毀 | 既有關閉處理失敗。銷毀清除而不遞送 | kernel 銷毀先於保留 runner 的釋放與受防護的清除 | 停止產生的工作被丟棄。外部根（root）仍拒絕清除 |
| live 託管執行（hosted runs）棄置 | drop run future 可能使關閉不完整 | 報告 future 先於節點返回 drop。之後的銷毀嘗試清理 | 區分受 await 的取消與棄置（abandonment）。驗證捕獲（capture）釋放與受防護的清理 |

live 的所有權（ownership）由[執行客戶端門面（facade）](../../../crates/live/src/execution/client.rs)、[報告 task 生命週期](../../../crates/live/src/node/reconciliation.rs)、[節點生命週期](../../../crates/live/src/node/mod.rs)與 [Python 託管執行（hosted runs）擁有者](../../../crates/live/src/python/node.rs)實作。

### 回測邊界

回測結算是集中排程的參考作法，不是時間戳結尾的單一次排空。計時器處理器（handler）在下一個處理器（handler）之前結算自己的工作——同時間戳亦然。venue 處理會在結算前釋放其借用。把所有排空移到最外層迴圈會改變這些邊界。啟動的資料命令與回呼（callback）趟次，同樣無法在不改變交易命令執行時點的情況下使用無限制的結算。

### Live 啟動與 standalone 生命週期

#### 啟動順序

保住啟動順序：金融商品（instrument）事件要先進入快取，然後執行客戶端才能連線、訂閱命令才能被處理。

live 啟動成功後，`run_with_mode` 會在 trader 啟動、插件啟動與啟動系統派發之後、選取下一個 channel 訊息之前，到達第一次執行迴圈（running loop）排空。除非某個已指認的生產者與順序要求確立了更早排空的需要，否則使用這個既有邊界。

連線 future 在其 await 期間持有可變的引擎借用，啟動對帳（reconciliation）期間的大量狀態（mass status）請求也是如此。僅它們完成，不足以支撐再設一個排空點。重放與啟動失敗走各自的出口，需要各自的所有權（ownership）證明。

#### Standalone 生命週期限制

對 `LiveNode::start` 與 `stop` 的 standalone 呼叫不會運行連續的事件迴圈。`start` 回傳時 runner 仍被保留。停止或 abort 會處理 runner 的待決訊息。這條路徑仍作為測試與嵌入的構建塊受到支援，維持既有的同步回呼（callback）。`finish_startup_trader` 裡單獨一次排空無法提供佇列回呼（callback）延續。

`LiveNode` 的初次佇列回呼（callback）啟用，僅限於掌管節點事件迴圈的 Rust `run`／`run_with_mode` 與 Python `run`／`run_async`。經 standalone `start`／`stop` 的佇列遞送則暫緩。在回呼（callback）受理之前，啟用必須拒絕以 standalone 啟動的佇列遞送並給出明確錯誤；不得靜默退回同步遞送，也不得讓回呼（callback）未被遞送。這項限制針對的是 standalone 啟動，不是透過正在運行事件迴圈之節點的 handle 發出的停止請求。

佇列化的 actor 遞送與這項拒絕尚未實作。強制這條生命週期限制是一項啟用要求，不改變既有的 standalone API。

#### 託管執行的取消與棄置

託管執行（hosted runs）受 await 的取消會驅動優雅關閉（graceful shutdown）。在宿主（host）迴圈仍在運行時丟棄該執行，則可能在關閉完成前就 drop 它的 future。該路徑上不保證回呼（callback）遞送。啟用覆蓋必須把棄置（abandonment）後的所有權（ownership）釋放與受防護的銷毀清理，與優雅關閉（graceful shutdown）分開驗證。

run future 被 drop 時會釋放報告借用，但不會自行執行報告 task 的取消清理，也不會沖刷遞延的金融商品（instrument）更新或移除目標查詢標記。

### Live 停止與終端清理

`LiveNode::finalize_stop` 無法單獨掌管回呼（callback）清理（teardown）：呼叫端仍持有 channel 接收端，且正常關閉之後還會處理緩衝事件。`start`／`stop` 路徑保留其 runner，而 `run_with_mode` 在本地掌管接收端。終端清理的擁有者是 `LiveNode::dispose`，不是正常停止、也不是執行迴圈的結尾。

:::info 終端所有權（ownership）清理
`LiveNode::dispose` 依以下順序執行回呼（callback）清理：

1. 銷毀 kernel。釋放 runner 之前，確保沒有任何引擎或元件借用殘留。
1. 釋放保留的 runner 並丟棄其待決訊息，包括銷毀期間由停止回呼（callback）排入的工作。
1. 記錄任何已閂住的回呼（callback）失敗，接著嘗試清除回呼（callback）狀態；記錄清理被拒，而不強制重置。

銷毀不得變成另一個回呼（callback）遞送迴圈。保住正常停止與 runner 重用。不得為了讓清除成功，而在正常停止或執行迴圈結尾關閉 channel。保留 runner 的釋放歸銷毀掌管。
:::

drop runner 並不能證明所有根（root）都已釋放。清除仍必須拒絕活躍作用域或外部保留的根（root），在不強制重置的情況下回報失敗。被拒的清除會讓回呼（callback）狀態保持原樣；釋放阻擋的所有權（ownership）之後，可以重試銷毀。驗證：

- 保留 runner 中一則帶根（root）訊息，會在銷毀前阻擋清除，並由銷毀釋放。
- 停止產生的帶根（root）訊息由銷毀丟棄，不遞送回呼（callback）。
- 所有權（ownership）允許時，執行迴圈的致命（fatal）閂鎖會在銷毀時清除。
- 外部所有權（ownership）持續阻擋清除。

### 必要的邊界驗證

#### 序列要求

邊界變更需要對以下各項做確切序列斷言：

- 回測啟動在第一個輸入之前的資料命令與回呼（callback），且交易命令保持排隊。
- live 的金融商品（instrument）處理先於執行連線，加上已啟用路徑所需的任何順序。
- 同時間戳計時器與回呼（callback）產生的命令，先於下一個計時器或時間推進。
- 跨有界趟次的延續、live 停止資格，以及不變的僅 channel 排程。
- 正常停止產生的工作對照 fatal abort 丟棄，加上根（root）仍在時的清理拒絕。
- 在回呼（callback）受理之前，拒絕以 standalone live 啟動的佇列遞送，同時保住同步的 standalone 行為與運行中節點經 handle 的關閉。

這些序列檢查是啟用要求，不是 live 佇列遞送已實作的證據。以真實的 native 與 Python 元件驅動已啟用的路徑。僅私有派發器測試無法確立 runtime 借用在所選邊界結束。

#### 存取強制

對每條已啟用的路徑：經既有受理機制預留，並為叫用取得受檢的元件存取。盤點回呼（callback）可觸及的每個引擎、client 與快取存取——actor 的配置（allocation）guard 不保護那些各自獨立的借用或未受檢 handle。實作必須在叫用回呼（callback）之前確立相容的存取；僅 actor guard 成功並不足夠。

#### 待決報告測試

用一個明確的測試同步點讓報告請求保持待決。驅動真實的回呼（callback）路徑，在釋放報告前後，斷言其確切的事件與命令序列。在路徑可達之處，涵蓋成功完成、逾時、關閉取消與託管執行（hosted runs）棄置（abandonment）。

報告待決期間，共用的命令存取可以繼續；可變的 client 存取必須等到衝突借用結束。若路徑需要遞延，保住發布順序與報告 future 的進展。不得把宣告安全排空邊界上的忙碌佇列頭（busy head）變成無界重試——[致命（fatal）的停滯遞送規則](../../../docs/developer_guide/callback_dispatch.md#draining-and-progress)仍然適用。

既有的 [live 節點測試](../../../crates/live/tests/integration/node.rs)涵蓋報告序列化、遞延金融商品（instrument）更新與逾時及關閉清理，但不會驅動 production 的佇列 actor 遞送，不能取代這些路徑特定的啟用測試。

## Runtime 整合

[根（root）傳播測試](../../../crates/common/src/actor/dispatch.rs)涵蓋同步與 live runtime 中的保留延續、資料與交易命令，包括遞延的交易子命令。live 資料與執行事件 channel 也會跨越混合的 channel 轉接與[啟動緩衝](../../../crates/live/src/node/mod.rs)保留根（root）。

### 回測

回測在啟動資料命令批次、命令與執行事件結算、以及計時器處理器（handler）之後呼叫邊界排空。每個回呼（callback）趟次處理有界數量的槽位（slot）。在模擬時間推進之前，只要回呼（callback）或同步命令仍待決，結算就持續進行。僅有保留根（root）不會讓結算繼續。啟動期間交易命令持續保持排隊，直到正常結算。

派發錯誤會傳播出回測執行並觸發 abort 清理。trader 啟動失敗也會停止引擎並丟棄待決的同步命令。abort（`abort_run`）、重置與銷毀會在清除回呼（callback）捕獲（capture）之前，釋放同步命令批次。外部保留的工作仍可能阻止回呼（callback）清理。正常結束（`end_impl`）會在清除派發器之前排空殘餘工作。

### Live 執行迴圈

live 執行迴圈（running loop）在選取下一個事件之前排空一個有界回呼（callback）批次，並在回呼（callback）待決時讓出。待決回呼（callback）無需另一個 channel 訊息即可恢復。停止訊號在批次之間保持資格。既有的 channel 優先順序與「僅在 channel 上讓出」維持不變。

回呼（callback）失敗時：

- **standalone runner**：回傳錯誤，不關閉 channel、不丟棄其中的訊息。
- **live 節點**：觸發既有關閉，並跳過殘餘事件窗與最終緩衝派發。接收端 drop 時，丟棄待決的 channel 訊息，包括停止回呼（callback）排入的命令。

兩條路徑都保留致命（fatal）的回呼（callback）閂鎖，且不清除回呼（callback）所有權（ownership）。

啟動與殘餘沖刷不整合回呼（callback）排空。銷毀會在嘗試回呼（callback）清理之前釋放擁有的工作，而不遞送回呼（callback）。啟用仍需要針對 live 生命週期路徑的明確排程與所有權（ownership）覆蓋，不得假設每個生命週期方法都需要一次排空。

live 報告 future 可以跨越迴圈迭代保留共用的 client 借用。僅迴圈頂端的排空，無法為需要可變 client 存取的回呼（callback）確立安全。佇列回呼（callback）啟用必須把這些保留借用納入考量。

### 啟用要求

這些邊界不會啟用佇列 actor 遞送。啟用之前，runtime 整合必須：

- 啟用額外回呼（callback）路徑或引入可重用的呼叫儲存時，保住[獨立入口（ingress）邊界](../../../docs/developer_guide/callback_dispatch.md#sender-types-and-ingress)。
- 完成終端銷毀之外的 live 生命週期排空邊界與所有權（ownership）覆蓋。
- 在受理佇列回呼（callback）之前，強制 [live 生命週期限制](../../../docs/developer_guide/callback_dispatch.md#live-startup-and-standalone-lifecycle)。
- 為每條已啟用的回呼（callback）路徑，確立 native 與 Python 的所有權（ownership）安全。
- 以完整的回測與 live runtime 生命週期驗證佇列回呼（callback）。
- 在同步核心與回測中，透過 native 與 Python 元件證明確定性的回呼（callback）序列，涵蓋巢狀發布、扇出（fan-out）、回呼（callback）產生的命令、同時間戳工作，以及跨排空批次的延續。僅有最終計數與餘額，無法證明順序。

公開的交易訊息與其直接的 `dispatch()` 路徑，不跨執行緒攜帶回呼（callback）情境。同步佇列私有地掌管其情境。live 命令 channel 使用下述信封（envelope）。僅 runtime 排空無法確立完整的 live 生命週期整合或後端一致性（parity）。

## 私有派發原語

actor 模組包含私有的存取、受理、發布、呼叫與儲存原語。資料與交易命令在同步與 live runtime 中保留[回呼（callback）根（root）](../../../docs/developer_guide/callback_dispatch.md#callback-roots-and-budgets)。本地發出的 live 資料、執行與系統訊息以及時間事件，經其 channel 保留根（root）。

production 的 actor 查找、元件存取與訊息匯流排（message bus）路徑不使用佇列回呼（callback）遞送。要啟用該遞送，runtime 邊界需要 native 與 Python 的所有權（ownership）支援。僅這些原語與 runtime 排空無法確立 runtime 所有權（ownership）安全，也無法確立 native、直接與動態回呼（callback）之間的一致性（parity）。

### 發布與受理

發布作用域會在同步訂閱者執行之前，預留一個**序號（ordinal）**（流水號）。回呼（callback）預留依發布序號、再依受理序號排序，因此巢狀發布會排在其外層發布所有待決收件者之後。

作用域會巢狀，並依 stack 順序 drop。drop 一個作用域會還原發布狀態，而不遞送回呼（callback）。發布 unwind 會閂住一個致命（fatal）錯誤。

`publish_any` 與共享的型別化發布（typed publish）路徑，會在匯流排 tap 與同步訂閱者執行之前進入作用域。`try_publish_any` 在其初始匯流排存取檢查之後做同樣的事。作用域在巢狀的型別化與 `Any` 發布之間保住預留順序。經這些路徑 unwind 會閂住致命（fatal）的派發錯誤——即使沒有回呼（callback）排隊、或呼叫端隨後接住了該 panic。

發布作用域為預留排序，但不受理標準（canonical）回呼（callback）、也不排空它們。

受理（admission）會在呼叫端構建擁有的捕獲（capture）之前，預留計數、已知儲存與一個佇列槽位（slot）：

- 成功的預留會接受其捕獲（capture），即使另一個操作隨後閂住失敗。
- 未完成的預留會阻擋後續遞送與清理（teardown）。
- 取消會留下一個槽位（slot），由明確排空或清理（teardown）釋放。
- actor 的預留會保留註冊身分，因此同一配置（allocation）被替換或重新註冊時，會跳過過時的處理器（handler）。被跳過的遞送，仍計為對其根（root）預算的一次完成。

### 排空與進展

一次排空（drain）最多處理供給它的**槽位（slot）預算**，包括已取消的槽位。佇列的第一個回呼（callback）無法取得其元件的獨占存取時，佇列處於**忙碌佇列頭（busy head）**狀態，這會阻擋後續遞送。

私有邊界排空在明確排空之上加了更嚴的合約，其呼叫端必須確立安全的遞送點：

| 明確排空結果 | 意義 | 邊界排空行為 |
| ------------ | ---- | ------------ |
| 佇列為空 | 沒有殘留的排隊槽位 | 正常回傳 |
| 槽位（slot）預算耗盡 | 該趟次之後仍有槽位 | 正常回傳。不是停滯 |
| 遞延進入 | 發布、遞迴排空、清理（teardown）或受檢存取阻止進入 | 回報活躍工作。不閂住失敗 |
| 未完成的佇列頭預留 | 第一個預留還沒有捕獲（capture） | 回報活躍工作。不閂住失敗 |
| 忙碌佇列頭（busy head） | 無法取得元件獨占存取 | 閂住致命（fatal）的停滯遞送錯誤 |

遞延進入不做任何工作。未完成的佇列頭預留或忙碌佇列頭（busy head），可能出現在同一趟次較早的遞送之後。**錯誤結果不附遞送計數。**邊界上的忙碌佇列頭（busy head）是致命（fatal）的，即使較早的回呼（callback）已有進展。耗盡槽位（slot）預算（包括用在已取消槽位上）不是停滯遞送。

佇列空了，不代表所有保留根（root）都已釋放。僅所有權（ownership）帳務本身，不足以構成繼續排空的理由。邊界排空保留第一個致命（fatal）錯誤，並讓排隊中的捕獲（capture）保持被持有，直到明確清理（teardown）。

:::warning 排空（drain）之前釋放外層借用
guard 的解構只釋放存取，不會排空回呼（callback）。呼叫端還必須在排空之前，結束外層包裹的引擎、快取與其他未追蹤借用。
:::

#### Unwind 期間的排空

在 panic unwind 期間進入的排空，即使原本成功，也會在退出時閂住一次致命（fatal）遞送失敗——即使其佇列為空。其回傳結果仍為成功；該失敗可經回呼（callback）失敗檢查取得，並阻止下一次邊界排空。

### 回呼根與預算

**根（root）**掌管一次外來發布或預留的遞送預算，以及它造成的所有回呼（callback）工作。發布順序不取決於工作由哪個根掌管。

- 巢狀發布與預留繼承活躍根（root）。
- 沒有活躍根（root）的發布，會在第一次回呼（callback）受理或命令送出時啟動一個根；空作用域不配置任何根。
- 在發布作用域之外，每次受理都會啟動獨立的根（root），除非已有根活躍。

#### 遞送預算與槽位預算

每次完成的遞送，對其根（root）的預算計數一次。忙碌嘗試與已取消槽位（slot）不計數，但已取消槽位仍會消耗排空的槽位預算。

達到鏈上限時，派發會在運行下一個就緒回呼（callback）之前，閂住致命（fatal）的失控（runaway）錯誤。被擋下的回呼（callback）保持排隊，等待明確清理（teardown）。**致命（fatal）錯誤會讓整個派發器停擺**——即使各根（root）的預算是分開的。

### 保留工作與清理

排隊的槽位（slot）、活躍作用域與保留的呼叫工作，會讓其根（root）持續存活。**佇列變空，不會重置倖存根（root）的預算。**保留儲存會捕獲（capture）活躍根（root），沒有活躍根時則啟動一個。該儲存增長時保住其根。

#### 恢復與儲存重用

經 `with_chain` 恢復保留工作，會讓其根（root）在該次呼叫期間活躍；回傳或 unwind 會還原外層根。呼叫批次對每個保留值使用此機制。恢復工作本身不算一次遞送。每個呼叫批次只在單次準備與叫用之內有效；其後備配置（allocation）不決定後續值的根（root）——每個值捕獲（capture）自己受理當下活躍的情境。

#### 獨立計時器觸發

回呼（callback）註冊與因果所有權（ownership）有各自的生命週期。重用已註冊的計時器回呼（callback），不會重用某次觸發的預算。每個獨立的 live 時間事件信封（envelope）都會在回呼（callback）查找與叫用之前確立自己的作用域——即使遞送發生在另一個活躍作用域之內。保留延續保住其原始根（root）。僅儲存重用，不會讓無關事件成為延續。

#### 銷毀與釋放

已遞送捕獲（capture）的解構器，會在該次遞送的根（root）活躍時運行，unwind 期間亦然。未叫用的批次值在被銷毀時，也會還原其根。

最後一個擁有者 drop 時，根（root）及其儲存計費才釋放。取消、失敗的批次與明確清理（teardown），使用與其他保留儲存相同的所有權（ownership）清理。保留工作在釋放之前，會阻止清理（teardown）。

### 失敗清理

溢位會閂住第一個致命（fatal）失敗，並在不構建捕獲（capture）的情況下拒絕後續預留。同步門面（facade）效應可能在 runtime 於安全邊界（safe boundary）回報該失敗之前，就已經完成。排隊槽位（slot）保持被持有，直到明確清理（teardown）。失敗的呼叫批次會在準備退出且其 guard 釋放後，釋放其捕獲（capture）。

清理（teardown）順序是強制的：

1. 在清除重置閂鎖之前，回報致命（fatal）錯誤。這是呼叫端的責任。
1. 在清理（teardown）開始之前，結束所有活躍的發布、預留、呼叫、鏈、排空與存取作用域。清除會拒絕活躍作用域與外部保留的根（root）。
1. 先分離儲存，再釋放捕獲（capture）。
1. 釋放捕獲（capture）。

清理（teardown）在整個清除過程中，拒絕解構器驅動的受理。

#### 準備與解構器安全

呼叫準備把批次擁有者留在取得 guard 的那次呼叫之外。遭拒或 unwind 時，先前轉移的捕獲（capture）會存活到那些 guard 釋放為止。呼叫端在構建每個捕獲（capture）之前預留，並在該次呼叫之內取得準備 guard。原語無法掌控作者程式碼在持有借用時構建、或明確銷毀的任意區域變數。解構器不得在既有 unwind 期間 panic。

## 重入與派發診斷

### 元件存取衝突

[ComponentAccessError](../../../crates/common/src/component.rs) 描述受檢的元件狀態存取失敗時，所涉及的資源與嘗試的操作。這些診斷已適用於同步路徑，但不代表佇列遞送已啟用。衝突可能源自回呼（callback）重入，也可能只是普通借用持有過久；訊息不會指認持有者或其呼叫堆疊。

| 變體 | 訊息前綴 | 意義與行動 |
| ---- | -------- | ---------- |
| `NotRegistered` | `Cannot access {resource} during {operation}: the actor is not registered` | 註冊尚未供給該資源。先註冊元件再存取。 |
| `ReadConflict` | `Cannot read {resource} during {operation}: it is already mutably borrowed` | 讀取之前，先釋放既有的獨占借用。 |
| `WriteConflict` | `Cannot modify {resource} during {operation}: it is already borrowed` | 變更之前，先釋放既有的共享或獨占借用。 |

native 的 `try_cache_ref()` 與 `try_clock_mut()` 會回傳這些錯誤；對應的 `cache_ref()` 與 `clock_mut()` 則以相同診斷 panic。見 [native 存取方法](../../../docs/concepts/rust.md#dataactornative-methods)。

可攜式 Rust 門面（facade）也會回報存取衝突：

- [CacheApi](../../../crates/common/src/cache/api.rs) 的不可失敗讀取方法，會以 `ReadConflict` 與操作 `cache read` panic。`get()` 經 `anyhow::Result` 回傳該衝突，操作為 `get`。可失敗（fallible）的 `try_*` 查找，則經查找錯誤的 `Access` 變體回傳，操作為方法名，如 `try_position`。
- 以 native 後備的 [ClockApi](../../../crates/common/src/clock/api.rs)，會在讀取衝突時以 `ReadConflict` panic；計時器與警示 setter 經 `anyhow::Result` 回傳 `WriteConflict`；`cancel_timer()` 與 `cancel_timers()` 在該衝突上 panic。時鐘診斷會指名嘗試的方法。以處理器（handler）後備的時鐘，則委派給其處理器（handler），而不做這些 native 借用檢查。

Python actor 的訊號訂閱與退訂，會把衝突的 actor 借用映射為 `RuntimeError`——資源為 `Python actor`、操作為 `subscribe_signal` 或 `unsubscribe_signal`。這不涵蓋每一條 Python 或 native 存取路徑。

診斷衝突：

1. 在 traceback 中定位嘗試的操作。
1. 從任何同步發布、命令派發或生命週期呼叫，追溯外層借用。
1. 在程式碼可能重入同一資源之前，結束該借用。在 native 程式碼中，以短作用域讀取或複製所需狀態、釋放 guard，然後再發布或派發。

不要繞過借用檢查，也不要在衝突作用域活躍時反覆重試。搬移回呼（callback）排空，需要[排空邊界設計](../../../docs/developer_guide/callback_dispatch.md#drain-boundary-design)中的所有權（ownership）與序列證明。

元件生命週期登錄表（registry）操作，另行以 `Component '{id}' is already mutably borrowed` 拒絕重疊存取。這項以 ID 為準的檢查，既不同於資源借用、也不同於私有的回呼（callback）配置（allocation）guard；兩者都無法為未受檢存取確立安全性。

### 回呼派發器失敗

[CallbackDispatchError](../../../crates/common/src/actor/dispatch.rs) 揭露以下診斷。`InvalidDestination`、`Stalled` 與 `Runaway` 描述佇列遞送失敗。目前 production 路徑不受理這些回呼（callback），因此這些變體仍屬私有整合與測試行為。其他診斷在佇列 actor 遞送未啟用期間，已可能經由發布作用域、命令根（root）帳務、runtime 排空或清理出現。

派發器保留第一個致命（fatal）失敗；後續邊界排空會回報它，而不再遞送更多回呼（callback）。已完成的同步效應與回呼（callback）效應不會回滾。

| 變體 | 訊息 | 意義與行動 |
| ---- | ---- | ---------- |
| `Overflow` | `Callback storage limit exceeded` | 回呼（callback）受理、保留儲存或命令根（root）配置超出容量。檢查捕獲（capture）與保留工作。 |
| `InvalidDestination` | `Invalid callback destination` | 受檢的 actor 遞送發現型別不符。驗證已註冊的 actor 型別與處理器（handler）目的地。 |
| `SequenceExhausted` | `Callback publication sequence exhausted` | 排序計數器無法推進。停止派發並依清理（teardown）處理。 |
| `PublicationUnwound` | `Callback publication unwound` | 發布作用域 unwind。檢查原始 panic——即使有呼叫端接住它。 |
| `DeliveryUnwound` | `Callback delivery unwound` | 排空作用域在 unwind 期間退出。檢查原始 panic。 |
| `Runaway` | `Callback chain delivery limit exceeded` | 單一根（root）耗盡其累計遞送預算。檢查跨回呼（callback）與命令的回饋迴圈。 |
| `Stalled` | `Callback delivery stalled at a safe boundary` | 佇列頭無法在宣告的安全邊界上運行。修正存取所有權（ownership）或邊界位置。 |
| `Active` | `Callback work or access is still active` | 排空進入、未完成的預留，或清理（teardown）所有權（ownership）阻止該操作。釋放阻擋的作用域或保留根（root）。 |

`Active` 是操作層的拒絕，本身不閂住致命（fatal）失敗。live 執行迴圈仍會因這個排空錯誤退出；節點若在運行中，則發起關閉。安全邊界上的忙碌佇列頭（busy head）確實會閂住 `Stalled`。反覆排空不是恢復策略。未完成的預留，可以在較早回呼（callback）已運行之後拒絕排空，且錯誤結果不附遞送計數。

依循[失敗清理](../../../docs/developer_guide/callback_dispatch.md#failure-cleanup)之前，先保住原始失敗。live 銷毀期間，`Callback dispatch failed before disposal cleanup: ...` 回報既有閂鎖；`Failed to clear callback dispatch during disposal: ...` 回報清理被拒。重試銷毀之前，先釋放外部保留的工作。不得強制清除所有權（ownership），也不得把清理當成回滾。

## 同步命令

命令的譜系（ancestry）取決於送出當下的情境：

- 有活躍根（root）時，命令會捕獲（capture）它——包括在回呼（callback）遞送與保留工作恢復期間。
- 在發布或命令處理作用域之內，必要時一次送出會啟動該作用域的根（root）。
- 在這些作用域之外且無活躍根（root）時，送出不帶根；處理端會在第一次受理回呼（callback）工作、或送出巢狀命令時，建立獨立的根。

同一排空批次的命令，不會僅因一起運行就共用根（root）。處理與銷毀會在回傳或 unwind 時，還原外層根。

### 批次與子命令順序

命令排空依序處理進入時收集的批次。其處理器（handler）經同步 sender 排入的命令，保持排隊等待後續排空。交易處理器（handler）還可以捕獲（capture）遞延子命令：這些子命令在收集批次的下一個命令之前，依捕獲順序、深度優先地運行。每個子命令捕獲（capture）捕獲當下活躍的根（root）——包括暫時的巢狀情境——而不是在其處理器（handler）回傳後，沿用父命令的情境。直接端點路由維持不變。

佇列與派發幀的借用，會在處理器（handler）運行或被棄命令銷毀之前結束。命令處理不算回呼（callback）遞送，也不會自動排空回呼（callback）。

### Panic 與溢位

處理器（handler）panic 時，panic 會傳播。收集批次中未處理的命令與待決的遞延子命令，會在各自的情境下被銷毀；新排入的命令保持排隊。被捕獲（capture）的根（root）讓回呼（callback）帳務保持存活，並在這些命令釋放它們之前，阻止明確的派發器清理（teardown）。被棄命令也會在執行緒清理（teardown）時，釋放其捕獲的所有權（ownership）。

回呼（callback）儲存上限不拒絕命令送出。若一次送出需要根（root），而其配置（allocation）超出這些上限，會在命令仍在排隊時，閂住回呼（callback）溢位。命令條目不消耗回呼（callback）保留單位上限，命令 payload 與佇列容量也不計入已知回呼（callback）儲存。每個根配置（allocation）只計費一次。

:::warning 命令傳輸不是回呼（callback）預算
這些上限不約束命令佇列記憶體，也不約束只產生命令的迴圈。
:::

## Live 命令與事件通道

live 資料與交易命令的 sender，只在構造 sender 的執行緒上捕獲（capture）根（root）。請在 runtime 執行緒上構造 sender。來自其他執行緒的送出是獨立入口（ingress）——即使另一個 runtime 在彼處有活躍根（root）也是如此。派發信封（envelope）承載發送安全 token。回呼（callback）根與帳務保持執行緒區域（thread-local）。在其他執行緒處理帶根（root）的信封（envelope），會在派發之前 panic。

### 派發與緩衝

信封（envelope）跨越啟動緩衝、runner 輪詢與關閉排空，保留譜系（ancestry）。交易子命令捕獲（capture）自己活躍的根（root），並保住深度優先順序。在節點的輪詢命令路徑上，執行觀察器會在每個相符端點派發（包括子命令）之前運行。處理無根（root）的信封（envelope），會啟動一個獨立、惰性（lazy）的根作用域。這不會啟用佇列回呼（callback），也不會自動排空它們。

啟動緩衝在把執行批次拆成個別委託（order）時，保住每個事件的根（root）。獨立批次在派發之前保持獨立。報告仍在緩衝的委託（order）事件之前排空，帳戶事件仍立即處理。節點的執行觀察與成交（fill）簿記，在收到事件的情境下運行。事件傳輸本身不消耗回呼（callback）遞送預算。

### Sender 型別與入口

live 資料、執行與系統事件的 sender 使用 `EventSender<T>`——`DispatchSender<T>` 的別名——信封（envelope）與命令同為 `DispatchMessage<T>`。系統命令與時間事件也使用此 sender。runtime 繫結（binding）確立擁有者執行緒。在該執行緒上同步發出的事件，繼承活躍根（root）；外來執行緒的送出，與無活躍作用域的送出，保持獨立。情境不會跨任意 spawn 的 task 或 await 點傳播。

### 系統與時間事件

系統事件與命令在啟動緩衝、輪詢與關閉期間，保住其信封（envelope）。時間事件遞送會在解析並叫用回呼（callback）之前，還原信封（envelope）情境。計時器註冊不捕獲（capture）根（root）：排程觸發獨立進入，重用回呼（callback）不會在多次觸發之間共用預算。從活躍回呼（callback）作用域同步送出的時間事件，則繼承該作用域。回呼（callback）租約、取消與清理維持既有行為。回呼（callback）傳輸本身不消耗遞送預算。

### Standalone sender

standalone client 可以把普通的 Tokio sender 轉換為 `EventSender<T>`，以保留直接的領域事件接收端。該模式不攜帶回呼（callback）情境，live runner 的 channel 繫結（binding）也不使用它。事件 payload 與 channel 容量，一如命令 payload 與佇列，都在回呼（callback）儲存帳務之外。

### 跨執行緒銷毀

| 銷毀執行緒 | payload 情境 | 根（root）釋放 |
| ---------- | ------------ | -------------- |
| 擁有者執行緒 | drop payload 時，還原該訊息的根（root） | 在擁有者執行緒上釋放所有權（ownership） |
| 外來執行緒 | 無法恢復擁有者執行緒的情境 | 經清理佇列釋放 token，而不存取擁有者的根（root） |

擁有者會在下一次 channel 捕獲（capture）或派發、回呼（callback）靜默（quiescence）檢查、或派發器清除時，回收外來執行緒的釋放。執行緒清理（teardown）也會釋放它們。派發信封（envelope）、執行緒區域（thread-local）情境登錄表（registry）容量與清理佇列儲存，都在回呼（callback）儲存上限之外。

## 儲存限制

私有上限為：

- **保留單位**：至多 65,536。呼叫捕獲（capture）與批次容量預留，與排隊回呼（callback）共用此計數，因此計數可能保守地超過回呼（callback）數量。
- **已知儲存**：至多 64 MiB。
- **回呼（callback）鏈**：每根（root）至多 1,048,576 次完成遞送。

這些上限是防禦性的安全熔斷，不是工作負載規模建議。它們擋下過度保留或過長的回呼（callback）鏈，但不確立可持續的事件速率，或安全的行程記憶體預算。上限屬內部性質，不暴露任何使用者配置。

### 計入的儲存

已知儲存包括：

- 回呼（callback）值、佇列槽位（slot）與可見佇列容量。
- 鏈配置（allocation）與呼叫 vector 容量。
- 呼叫端供給的堆積（heap）計費。

payload 量測涵蓋可存取的字串與 vector 容量、遞迴 JSON 內容、詮釋資料（metadata）條目、委託（order）事件集合、可見 book 條目與選擇權鏈條目。啟用 `defi` 時，還涵蓋直接持有的區塊鏈字串。

共用的 payload 儲存，可能被計入多次。資料型別名稱、主題（topic）與識別碼暴露字串切片，因此其計費涵蓋長度、不含無法存取的備用容量。遞送在途（inflight）期間，以及批次保留捕獲（capture）期間，計費持續持有。

:::warning 不是行程總記憶體上限
這套帳務不是行程總記憶體的上界。它排除：

- 配置器（allocator）簿記。
- 容量未經這些量測暴露的集合物件內部。
- intern pool 儲存與已註冊 actor 的配置（allocation）。
- 不透明的自訂資料 payload。
- Python 物件圖與動態模組儲存。
:::

呼叫端必須為其捕獲（capture）型別，供給已知的堆積（heap）計費；泛型預留無法檢視任意的擁有欄位。

## 後端相容性

私有的配置（allocation）guard 拒絕重疊的受檢存取。**未受檢存取與外層包裹的引擎／快取借用，仍在這些 guard 的保護之外。**native、Python 與動態後端之間的一致性（parity）尚未確立。

直接與動態後端必須保住同樣的回呼（callback）順序、元件獨占存取與生命週期資格要求。門面（facade）效應維持同步。[插件邊界規則](../../../docs/developer_guide/plugins.md#boundary-rules)適用於所有跨越動態函式庫邊界的值。回呼（callback）派發不會跨該邊界，隱式轉移配置（allocation）所有權（ownership）。

受理票券（admission ticket）與清理作用域，維持為框架機制；作者欄位、回呼（callback）簽名與標準（canonical）門面（facade）API，都不暴露它們。

## 譯註

1. 詞彙與 [Actor](../../../docs/concepts/actors.md) 頁及 live／execution 家族對照：dispatch 譯「派發」、delivery 譯「遞送」、handler 譯「處理器（handler）」。design_principles 頁「佇列回呼（callback）派發要求」節正文的 delivery 舊譯「傳遞」，已於 2026-10-18 家族調和批統一為「遞送」（networking／runtime_conformance／event_sourcing 等頁的「交付」同批收斂）；本頁 disposal／dispose 舊譯「處置」亦於同批統一為「銷毀」（message_bus／python_adapters 等頁基準形）。
2. 本頁新引入之譯詞已列入 glossary C 表：admission 受理、ordinal 序號、slot 槽位、capture 捕獲、root 根、retained work 保留工作、safe boundary 安全邊界、busy head 忙碌佇列頭、latch 閂住、runaway 失控、stalled 停滯、fatal 致命、abandonment 棄置、ancestry 譜系、admission ticket 受理票券、quiescence 靜默、standalone（獨立執行）、parity 一致性——首現括注為許可的輔助，後續自然化；drain 排空、flush 沖刷、activation criterion 啟用準則、fan-out 扇出沿 design_principles 先例同列 C 表；teardown 譯「清理（teardown）」已列 glossary B 表。仍待 glossary 收錄（建議已列 receipt 待裁決）：budget 預算、cleanup 譯「清理」，以對映 EN 兩詞的區分。
3. 原文同頁錨點（如 `#drain-boundary-design`）已改指原文路徑＋錨點——譯文標題為中文，GitHub 式錨點不匹配（同 networking／logging／event_sourcing 頁慣例）。
4. 錯誤訊息字串（`Cannot access {resource} during {operation}...`、`Callback storage limit exceeded` 等）為 runtime 逐字輸出，連同 `{resource}`／`{operation}` 佔位符保留原文不譯。
5. 本頁為 v2 原生頁面，無 v1 殘留。
