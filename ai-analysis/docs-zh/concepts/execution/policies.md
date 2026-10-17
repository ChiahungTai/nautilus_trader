# 執行政策（Execution Policies）

> 原文：[docs/concepts/execution/policies.md](../../../../docs/concepts/execution/policies.md) · 最後對齊 `55c0e82053` · EN blob: `0c447da61f80f9422163f8104846f6d9ccf2fbae`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

execution 家族的政策頁——NautilusTrader 跨分散式邊界與 venue（交易場所）協調本地狀態時，約束委託（order）命令、委託（order）事件、持久化與對帳（reconciliation）的文件化行為與已知限制。內容依序：政策摘要表（七條邊界一行一條）、委託（order）狀態（事件溯源（event sourcing）模型、套用順序、重複套用防護與 `event_id` 非通用去重鍵）、命令結果（證據三分法、失敗事件表、資格不符委託（order）與行程內（process-local）派發記錄、在途（in-flight）三狀態）、遞送與重試限制（安全測試與各請求的重複效果表）、傳輸前持久化（五步順序與持久化缺口 warning）、對帳（reconciliation）權威（部位（position）回報即市場曝險（exposure）的 fail-closed 保證、外部委託（external order）建立與認領），以及終態對帳（reconciliation）來源表（venue 明確回報 vs 在途（in-flight）重試耗盡、查無此單的本地合成終態）。互補頁：[執行（Execution）](../../../../docs/concepts/execution/index.md)（元件與路由模型）、[執行對帳（reconciliation）](../../../../docs/concepts/execution/reconciliation.md)（狀態恢復程序深掘）、[Orders](../../../../docs/concepts/orders/index.md)（委託（order）狀態流）。

## 正文

NautilusTrader 跨分散式邊界協調本地狀態與 venue（交易場所）。本頁定義約束委託（order）命令、委託（order）事件、持久化與對帳（reconciliation）的政策，包括其文件化行為與已知限制。解讀委託（order）狀態、實作執行 adapter 或設計 live 恢復程序時，請以本頁為準。

元件與路由模型見[執行（Execution）](../../../../docs/concepts/execution/index.md)。各委託（order）狀態與主要狀態轉換，見[Orders](../../../../docs/concepts/orders/index.md#order-state-flow)。

## 政策摘要

| 邊界         | 行為                                                                   | 限制                                                   |
| ------------ | ---------------------------------------------------------------------- | ------------------------------------------------------ |
| 委託（order）狀態 | 每個套用的事件都必須滿足委託（order）狀態機與身分檢查。                 | 單憑狀態無法辨別它是由 venue 證據或對帳（reconciliation）產生。 |
| 命令結果     | adapter 區分確定的本地失敗、確定的 venue 結果與未知結果。               | 傳輸結果不一定證明 venue 做了什麼。                     |
| 命令遞送     | 合約只在重複同一請求安全時，才重試改變狀態的命令。                     | 並非所有 adapter 都遵循該合約，且遞送不是恰好一次（exactly-once）。 |
| 事件套用     | 委託（order）身分與轉換檢查會拒絕無效事件；成交（fill）會拒絕重複的 `trade_id`。 | 沒有一體適用於所有事件類型、或跨失去之保留狀態的恰好一次（exactly-once）保證。 |
| 送出前持久化 | 快取在呼叫客戶端之前，先將委託（order）與已解析的執行客戶端來源（execution-client origin）入列。 | 內建快取後端不會等持久（durable）儲存完成，客戶端即可送出。 |
| 有界恢復     | 對帳（reconciliation）恢復回報的委託（order）狀態，不套用未受支援的成交（fill）經濟數字。 | 部分歷史無法證明歷史部位（position）經濟數字、已實現損益（PnL）或平均價格。 |
| 終態政策     | 對帳（reconciliation）可在配置的重試後，解決失蹤或逾時的委託（order）。  | 政策解析不是 venue 確認的駁回（rejected）或取消。       |

## 委託（order）狀態

委託（order）是事件溯源（event sourcing）的。每筆委託（order）以 `OrderInitialized` 開始，`OrderCore::apply` 會對照委託（order）身分與其當前狀態允許的轉換來驗證事件。它在變更委託（order）前，先拒絕無效的轉換或重複的成交（fill）`trade_id`，然後將每個被接受的事件附加到委託（order）的事件歷史。

[委託（order）狀態流](../../../../docs/concepts/orders/index.md#order-state-flow)顯示主要生命週期。模型也接受若干恢復與真實世界的邊界情況，包括命令待定期間收到的成交（fill），以及已取消委託（order）的遲到的成交（fill）。[Events](../../../../docs/concepts/events/) 底下的各事件頁記載其欄位與典型轉換。

### 順序

在同一個 live 節點內，runner 會將每個選中的訊息分支處理到完成，再選擇下一個。這將 kernel 側的委託（order）變更序列化。委託（order）依套用順序附加每個被接受的事件，不會依事件時間戳重排其歷史。

當多個 channel 同時就緒時，由 runner 的優先順序決定下一個處理哪個。來自獨立 adapter task 或 venue 的事件因此可能交錯，事件時間戳不定義全域 FIFO 順序。見[派發優先順序與過載行為](../../../../docs/concepts/live.md#dispatch-priority-and-overload-behavior)。

### 重複套用

NautilusTrader 不使用 `event_id` 作為委託（order）層級的通用去重鍵，也不保證所有委託（order）事件都恰好一次（exactly-once）套用。其較窄的防護為：

- 委託（order）會拒絕以某個 `trade_id` 最近記錄價格重複送達的成交（fill）；以新價格重複送達者，則重述（restatement）該交易的平均價格，不套用數量。
- 執行引擎（execution engine）防止同一個 `trade_id` 再次增加目標部位（position）的數量；它改將價格重述（restatement）路由到未平倉部位（position）的平均價格。
- 成交（fill）作廢（void）使用原始 `trade_id`，並拒絕重複、過時、衝突或累計過量的修正。
- 其他重複的生命週期事件仍必須通過狀態轉換。有些保留狀態的更新與重複的待處理請求是有效事件，可以再次附加。

這些檢查依賴快取中保留的委託（order）與部位（position）證據。恢復後的狀態在重啟後仍保有其先前的 trade ID 與事件歷史。若該狀態與所需的 venue 歷史不存在，NautilusTrader 無法從缺失的證據推斷恰好一次（exactly-once）套用。

以不同 trade ID 描述同一筆邏輯成交（fill）的回報會保持相異，並適用一般的超額成交（overfill）與完整性檢查。

選用的[事件儲存（event store）](../../../../docs/concepts/event_sourcing.md)有另一條獨立邊界。其擷取 adapter 會在有界的近期窗口內，對同一訊息身分的重複派發去重，重放則對每個儲存的序列條目各套用一次。這不會讓未提交的擷取變得持久（durable），也不會讓 venue 遞送變成恰好一次（exactly-once）。

## 命令結果

執行命令依可取得的證據決定結果：

| 證據             | 含義                                         | 結果                                                                 |
| ---------------- | -------------------------------------------- | -------------------------------------------------------------------- |
| 確定的本地失敗   | 驗證證明命令未被送出。                       | 當失敗可歸因於該命令時，對提交予以拒絕（deny），或對修改／取消予以駁回（reject）。 |
| 確定的 venue 結果 | 撮合引擎（matching engine）或 venue 明確確認結果。 | 套用對應的 accepted、updated、canceled 或 rejected 事件。             |
| 未知的 live 結果 | 命令可能已送達 venue，但結果未知。           | 讓命令保持在途（in flight），等待串流更新、輪詢、查詢或對帳（reconciliation）判定。 |

失敗事件取決於命令種類與失敗何時成為確定：

| 命令                            | 事件                  | 含義                                                     |
| ------------------------------- | --------------------- | -------------------------------------------------------- |
| 提交或提交委託（order）清單（order list） | `OrderDenied`         | 本地檢查阻止提交；不發出 `OrderSubmitted` 事件。          |
| 提交或提交委託（order）清單（order list） | `OrderRejected`       | 提交已進入執行，其後被證明失敗。                         |
| 修改                            | `OrderModifyRejected` | 請求的修改被證明失敗。                                   |
| 取消、全數取消或批次取消        | `OrderCancelRejected` | 請求的取消被證明失敗。                                   |

提交命令只針對符合資格的委託（order）評估。快取中的委託（order）一旦離開 `INITIALIZED` 或 `RELEASED`，即不符合資格。在派發至執行客戶端、到 `ExecutionEngine` 套用該客戶端第一個狀態事件之間，它也不符合資格。

對不符合資格的委託（order）：

- 重複的 `SubmitOrder` 會被略過。
- 指名它的 `SubmitOrderList` 會在不觸及客戶端的情況下被拒絕（denied）。`OrderDenied`（`ORDER_LIST_DENIED`）僅套用到清單中符合資格的成員。較早的提交保有自身生命週期，其後的客戶端事件照常套用。

**派發記錄僅存在於行程內（process-local）**：重置會清除它，且重啟後即不存在。重啟後，仍處於 `INITIALIZED` 的已派發委託（order）會視同其他未路由的委託（order）。此狀態持續到客戶端事件、或 venue 的取消或到期回報解決它為止。

對修改或取消的準備，NautilusTrader 只在失敗可歸因於該命令且證明其未被送出時，才發出對應的駁回（rejected）；否則只記錄失敗，不虛構結果。

成功的批次回應仍可能包含個別委託（order）的確定失敗。缺乏逐筆委託（order）證據的整體請求失敗，並不能證明每個子命令都失敗了。

:::warning[未知的 live 結果]
傳輸錯誤、逾時、斷線、task 取消、adapter 請求重試耗盡、缺少確認（acknowledgement）與傳輸後的解析失敗，通常會讓 venue 結果保持未知。HTTP 狀態碼與速率限制，只有在 venue 專屬語義證明命令未被接受時才具確定性。
:::

**在途（in-flight）委託（order）**正在等待結果判定：

- `SUBMITTED`：初始提交等待接受或駁回（rejected）。
- `PENDING_UPDATE`：修改等待確認。
- `PENDING_CANCEL`：取消等待確認。

### 遞送與重試限制

請求即使回應遺失，仍可能已送達 venue。NautilusTrader 不保證提交、修改或取消命令的恰好一次（exactly-once）遞送。

#### 安全測試

adapter 只在重複安全時，才重試暫時性失敗。重複在下列情況下是安全的：

- 不可能兩次套用狀態變更。
- 不可能變更第一次嘗試未指名的委託（order）。
- 不可能將先前的成功回報為駁回（rejected）。

只額外鑄造一個短時效工作階段權杖（session token）、不撤銷既有 session、也不建立持久憑證的重複，是安全的。

只有 venue 協定能讓其他重複變得安全：透過穩定的請求身分與重複偵測，或透過對同一目標的冪等語義。該保證在整個重試窗口內必須成立，包括目標委託（order）成交（fill）或取消之後，直到任何 venue 去重時鐘到期為止。

| 請求                                                                 | 重複效果                            | 嘗試次數                 |
| -------------------------------------------------------------------- | ----------------------------------- | ------------------------ |
| 提交或提交委託（order）清單（order list）。                          | 可能下出第二筆活躍委託（order）。   | 一次，除非安全測試成立。 |
| 修改。                                                               | 可能套用第二次修改。                | 一次，除非安全測試成立。 |
| 取消或依明確 ID 批次取消。                                           | 第二次回應可能回報駁回（rejected）。 | 一次，除非安全測試成立。 |
| 全數取消。                                                           | 可能取消兩次嘗試之間新下的委託（order）。 | 一次，除非安全測試成立。 |
| 其他改變狀態的請求。                                                 | 可能兩次套用該變更。                | 一次，除非安全測試成立。 |
| 只鑄造未使用短時效權杖、不撤銷 session、也不建立持久憑證的工作階段權杖（session token）請求。 | 再鑄造一個未使用的權杖。     | 暫時性失敗時重試。       |
| 讀取或其他冪等請求。                                                 | 不變更 venue 狀態。                 | 暫時性失敗時重試。       |

當安全測試不成立時，adapter 只送出請求一次。結果保持未知，直到串流更新、查詢、輪詢或對帳（reconciliation）解決同一語義命令為止。

:::warning[符合規範（conformance）不完全]
暫時性失敗可能讓某些委託（order）命令送出兩次，包括 Bybit、OKX 與 Kraken 現貨。該清單並非完整的普查。[重試閘門（gate）符合規範（conformance）](../../../../docs/developer_guide/adapters.md#retry-gate-conformance)表記錄了已檢查的 HTTP 閘門（gate）。
:::

#### 結果

失敗是否可安全重試，與 venue 結果是兩回事。失敗可以安全重試，而先前的嘗試仍不明。一旦某次嘗試可能已送達 venue，之後的失敗就保持不明，除非權威證據解決同一語義命令。

## 傳輸前持久化

建立客戶端委託 ID（client order ID）、發布 `OrderInitialized` 與送出 `SubmitOrder` 都是行程內（in-process）動作。它們本身不確認持久（durable）儲存。

對由內建執行引擎（execution engine）處理的提交：

1. 在最終執行客戶端呼叫之前，委託（order）已連同其 `ClientOrderId` 與 `OrderInitialized` 事件存在於快取。
1. 引擎選擇並驗證執行客戶端。
1. 快取將已解析的委託（order）到執行客戶端來源（execution-client origin）入列以待持久化，然後更新記憶體內的來源索引。
1. 引擎呼叫所選的 `ExecutionClient`。
1. 快取後端獨立於 venue 傳輸與確認（acknowledgement），處理其排隊的寫入。

當快取後端無法接受入列時，入列步驟會在客戶端呼叫之前失敗。入列成功不代表後備儲存（backing store）已提交委託（order）或來源。內建的 Redis 與 PostgreSQL 快取後端非同步處理這些寫入。

最後一步只是對 adapter `ExecutionClient` 的呼叫。adapter 擁有其後的 wire 送出，並將 venue 回應或串流更新映射為委託（order）事件。客戶端呼叫成功與 `OrderSubmitted` 事件，都不證明 venue 已接受。

:::warning[持久化缺口]
行程故障因此可能發生在 venue 收到委託（order）之後、本地委託（order）與來源變得持久（durable）之前。當 venue 回報該委託（order）時，啟動對帳（reconciliation）可以恢復它。但不完整的 venue 歷史可能讓節點沒有足夠證據重建完整的執行歷史。
:::

選用的[事件儲存（event store）](../../../../docs/concepts/event_sourcing.md)也是非同步擷取，不以持久（durable）提交作為訊息派發的閘門（gate）。live 重啟持續使用恢復的快取狀態，加上 venue 對帳（reconciliation）。

## 對帳（reconciliation）權威

快取的委託（order）事件流是本地衍生委託（order）狀態的來源。live 恢復期間，adapter 回報提供用來對齊該狀態的 venue 證據。對帳（reconciliation）依委託（order）狀態、成交（fill）與部位（position）三個階段套用回報，讓部位（position）檢查建立在已對帳（reconciliation）的委託（order）與成交（fill）狀態上。

恢復意味著：還原可用的快取狀態、對帳（reconciliation）可用的 venue 回報，並擋住 strategy 啟動屏障（barrier）直到啟動對帳（reconciliation）完成。它不證明 venue 回傳了完整歷史，也不證明所有未知的命令結果都已解決。

:::info[部位（position）回報是市場曝險（exposure）]
**明確的部位（position）回報是權威的。啟動對帳（reconciliation）期間，引擎不是在對帳（reconciliation）容差（tolerance）內對齊該回報，就是失敗封閉（fail closed）。**

權威的部位（position）回報：

- 一筆明確的開倉回報，含數量與方向。
- 一筆明確的空倉（flat）回報。

不構成空倉（flat）部位（position）的證據：

- 缺少回報。
- 數量為 null。
- 不發布部位（position）的 venue。

成交（fill）窗口不決定回報是否權威。缺少回報不代表空倉（flat）。

`generate_missing_orders` 預設啟用。引擎會產生讓本地狀態對齊該回報所需的委託（order）與成交（fill）。停用產生不會讓未解決的回報通過啟動。

此保證涵蓋部位（position）回報過濾器與金融商品（instrument）過濾器納入的回報，且以對帳（reconciliation）啟用為前提。未解決的回報會阻止 actor 與 strategy 啟動。
:::

對快取中不存在之委託（order）的回報可以建立外部委託（external order）。活動中的認領會將外部委託（external order）指派給某個 strategy。未認領的委託（order）使用 `EXTERNAL` strategy。見[外部委託（external order）建立](../../../../docs/concepts/execution/reconciliation.md#external-order-creation)。

當外部委託（external order）與成交（fill）的證據通過相同的對帳（reconciliation）規則時，它們仍參與部位（position）追蹤與投資組合（portfolio）計算。有界歷史的安全防護無論 strategy 是否認領該活動都適用。

啟動對帳（reconciliation）在 trader 元件啟動之前執行。啟動失敗會阻止節點啟動，除非有文件記載的相容路徑處理該特定情況。

### 終態對帳（reconciliation）來源

`reconciliation` 欄位識別經由對帳（reconciliation）產生的事件。它本身不區分 venue 狀態回報與本地政策解析。以下的本地政策解析，在提交保留不要求委託（order）保持未解決時適用。明確的 venue 狀態回報仍會對帳（reconciliation）保留的委託（order）：

| 證據路徑                                                     | 先前狀態                             | 終態事件                       | 可用的事件來源資訊                                                                   |
| ------------------------------------------------------------ | ------------------------------------ | ------------------------------ | ------------------------------------------------------------------------------------ |
| 明確的 venue 狀態回報                                        | 模型允許的任何轉換                  | `OrderRejected`／`OrderCanceled` | `reconciliation=true`。駁回（rejected）保留回報的原因，缺漏時為 `UNKNOWN`。取消保留任何回報的原因。 |
| 在途（in-flight）重試耗盡                                    | `SUBMITTED`                          | `OrderRejected`                | `reconciliation=true`，原因 `INFLIGHT_TIMEOUT`。                                       |
| 在途（in-flight）重試耗盡                                    | `PENDING_UPDATE`／`PENDING_CANCEL`   | `OrderCanceled`                | `reconciliation=true`，`reason=None`。                                                 |
| 全歷史（full-history）委託（order）在重試與定向查詢後仍失蹤  | `SUBMITTED`／`ACCEPTED`              | `OrderRejected`                | `reconciliation=true`，原因 `NOT_FOUND_AT_VENUE`。                                     |
| 全歷史（full-history）委託（order）在重試與定向查詢後仍失蹤  | `PARTIALLY_FILLED`                   | `OrderCanceled`                | `reconciliation=true`，`reason=None`。                                                 |

`submission_recovery_policy` 設定預設為 `SubmissionRecoveryPolicy::ResolveLocally`。使用 `SubmissionRecoveryPolicy::RetainUnresolved` 時，從未被接受的委託（order）在恢復耗盡後保有未確認狀態，包括待處理的取消或更新。Polymarket 客戶端無論配置的政策為何，都要求此行為。

對這些保留的委託（order），自動的逐筆委託（order）恢復查詢會停止，但之後的 venue 事件與回報仍可解決該委託（order）。已被接受的委託（order）持續使用上述本地解析規則。

:::warning[本地終態不是 venue 確認]
第一列由明確的 venue 狀態支撐。其餘各列是在操作者配置的重試政策到期後，還原出的終態本地狀態。它們不證明 venue 駁回（rejected）了提交、或取消了運作中委託（order）。
:::

`OrderCanceled.reason` 可承載 venue 回報的取消原因，但兩條合成的對帳（reconciliation）路徑讓它保持未設。沒有原因時，單憑事件無法區分 venue 回報的取消與這些合成路徑。需要該區別的消費者，必須保留相關的對帳（reconciliation）輸入與營運日誌。選用的事件儲存（event store）啟用時會擷取原始 venue 回報，但沒有任何 `OrderCanceled` 欄位承載政策原因。

查詢協調、近期委託（order）保護與失蹤委託（order）行為，見[runtime 檢查](../../../../docs/concepts/execution/reconciliation.md#runtime-checks)。

## 譯註

- 「命令結果」節的證據分類表、失敗事件表、未知結果 warning 與在途（in-flight）三狀態，復用 index.md rc7 前的既有譯文並依本頁 EN 骨架去重併入（index.md 頁尾原「待分流」小節已同步移除）。
- 新術語首現括注：空倉（flat）與執行客戶端來源（execution-client origin）已錄入 glossary B 表（origin 與 reconciliation 頁同譯）；仍待 glossary 收錄：重述（restatement）、工作階段權杖（session token）、屏障（barrier，strategy-start barrier）、全歷史（full-history）委託（order）、成交（fill）窗口（fill window）。
- 本頁對 concepts 原文頁的內部連結，依 corpus 慣例一律連 EN 原文。

## 相關指南

- [執行（Execution）](../../../../docs/concepts/execution/index.md)：元件角色、路由、OMS 行為與風控檢查。
- [執行演算法（execution algorithm）](../../../../docs/concepts/execution/algorithms.md)：TWAP、自訂演算法與衍生委託（spawned order）。
- [Orders](../../../../docs/concepts/orders/)：委託（order）型別、狀態與主要狀態流。
- [Events](../../../../docs/concepts/events/)：事件欄位、派發與委託（order）到部位（position）的效果。
- [執行對帳（reconciliation）](../../../../docs/concepts/execution/reconciliation.md)：啟動恢復、持續檢查與對帳（reconciliation）不變量（invariant）。
- [即時交易（live trading）](../../../../docs/concepts/live.md)：節點生命週期、派發政策、指標與關閉。
- [配置即時交易（live trading）節點](../../../../docs/how_to/configure_live_trading.md)：live 執行設定。
