# 執行對帳（Execution Reconciliation）

> 原文：[docs/concepts/execution/reconciliation.md](../../../../docs/concepts/execution/reconciliation.md) · 最後對齊 `55c0e82053`
> EN blob: `7b168bfa09796cd69f9f798520860ab568dce7ec`
> W0 結構遷移（2026-10-17）：主體自 concepts/reconciliation.md 遷入（遷移時對齊 `1c9513641e`），並去重併入原 concepts/execution.md 的對帳回報節族（併入節 EN 基準 `77ca77bd8d`）——見 [w0-mapping.md](../../../reports/docs-zh-reconciliation/w0-mapping.md)；W2a 已完成內容重對齊
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁說明 live 環境的執行對帳（reconciliation）：`LiveNode`／`ExecutionManager`／`ExecutionEngine` 的職責分工、啟動三段程序（委託（order）→成交（fill）→部位（position））、四種對帳（reconciliation）回報變體、僅委託（order）成交（fill）投影、外部委託（external order）建立與認領、執行客戶端來源（execution-client origin）繫結（binding）、提交恢復與耗盡診斷，以及 runtime 的在途（in-flight）檢查、未成交委託（open order）輪詢與 own books 稽核。本版的核心裁決：**明確的部位（position）回報是權威的數量目標**——引擎不是在容差（tolerance）內對齊它，就是失敗封閉（fail closed）；缺少回報不等於空倉（flat）。對 mosaic 而言，這是 live 狀態恢復的權威頁——重啟後本地事件溯源（event sourcing）狀態如何與 venue 對齊、證據不足時哪些經濟數字會被保守地不套用。互補頁：[執行（Execution）](../../../../docs/concepts/execution/index.md)（執行流程）、[執行演算法（execution algorithm）](../../../../docs/concepts/execution/algorithms.md)（主委託（primary order）／衍生委託（spawned order）模型）、[執行政策](../../../../docs/concepts/execution/policies.md)（命令結果分類）、[即時交易（live trading）](../../../../docs/concepts/live.md)（節點生命週期）。

## 正文

執行對帳（reconciliation）讓 venue 實際的委託（order）與部位（position）狀態，和系統內部的事件溯源（event sourcing）狀態對齊。本指南說明啟動時的狀態恢復，以及偵測 runtime 差異的持續檢查。

未解決的 live 命令結果是狀態分歧的來源之一。Nautilus 如何分類本地失敗、確定結果與未知結果，見[命令結果](../../../../docs/concepts/execution/policies.md#command-outcomes)。

完整的節點生命週期見[即時交易（live trading）](../../../../docs/concepts/live.md)。可用設定與建議值見[配置即時交易（live trading）節點](../../../../docs/how_to/configure_live_trading.md#executionengine-configuration)。

## 對帳（reconciliation）模型

live 執行以 venue 回報對帳（reconciliation）本地狀態。回測（backtesting）同時控制委託（order）執行與其產生的狀態，因此不需要 venue 對帳（reconciliation）。

兩種情境：

- **快取狀態存在**：以回報資料產生缺少的事件來對齊狀態。
- **無快取狀態**：venue 上的所有委託（order）與部位（position）都從頭產生。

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

:::tip
請將所有執行事件持久化到快取資料庫。這能降低對 venue 歷史的依賴，並讓對帳（reconciliation）擁有解讀較短歷史窗口所需的保留委託（order）與部位（position）狀態。
:::

### 元件職責

`LiveNode` 擁有 `ExecutionManager` 並排程週期性對帳（reconciliation）。manager 追蹤活動、重試與成交（fill）識別，解讀快取狀態，並準備對帳（reconciliation）事件。`ExecutionEngine` 將事件套用到委託（order）與部位（position），並處理個別執行回報（execution report）。

UML 圖顯示所有權（ownership）與相依關係。實心菱形代表所有權（ownership）；虛線箭頭由呼叫方指向它所使用的元件。kernel 擁有引擎與共享快取，此處省略以聚焦對帳（reconciliation）。

```mermaid
classDiagram
    direction LR

    namespace nautilus_live {
        class LiveNode
        class ExecutionManager
    }
    namespace nautilus_execution {
        class ExecutionEngine
    }
    namespace nautilus_common {
        class ExecutionClient {
            <<interface>>
        }
        class Cache
    }

    LiveNode *-- ExecutionManager : owns
    LiveNode ..> ExecutionClient : requests recurring reports
    LiveNode ..> ExecutionEngine : dispatches through kernel
    ExecutionManager ..> ExecutionClient : polls reports for standalone checks
    ExecutionManager ..> ExecutionEngine : applies startup events
    ExecutionManager ..> Cache : reads state and registers external orders
    ExecutionEngine ..> ExecutionClient : routes commands and requests reports
    ExecutionEngine ..> Cache : updates orders and positions
```

live client 門面（facade）在節點與引擎之間共享同一個 adapter 實例。事件迴圈處理其他工作時，進行中的回報請求可能持有 client 借用。金融商品（instrument）更新會延後到這些借用被釋放，再於請求完成或取消時沖刷。

在 `nautilus-live` 內，原始碼模組的職責劃分如下：

| 模組                        | 職責                                                     |
| --------------------------- | -------------------------------------------------------- |
| `node/mod.rs`               | 節點生命週期、事件迴圈與事件派發。                       |
| `node/reconciliation.rs`    | 週期回報任務、截止時間、取消與結果處理。                 |
| `execution/manager.rs`      | 對帳（reconciliation）狀態、決策與個別對帳（reconciliation）檢查。 |
| `execution/reconciliation.rs` | 共享型別、與狀態無關的決策，以及定向回報請求。          |

獨立的 `nautilus_execution::reconciliation` 模組提供與執行引擎（execution engine）共享的「回報轉事件」與算術操作。

對帳（reconciliation）在啟動與持續檢查時走不同路徑：

- **啟動**：manager 發布原始回報、套用委託（order）與成交（fill）事件、驗證歷史成交（fill）的套用，然後以更新後的快取評估部位（position）。
- **持續部位（position）檢查**：節點在要求 manager 產生合成事件之前，先協調權威成交（fill）查詢與派發。活動修訂能在請求或回呼（callback）期間偵測本地變更。套用權威成交（fill）會延後合成對帳（reconciliation），直到出現新的部位（position）回報。

準備失敗或未被引擎套用的成交（fill），同樣會延後合成對帳（reconciliation）。此延後只持續到自第一次失敗起經過 `position_check_threshold_ms` 為止，之後的檢查會跳過該成交（fill）並合成地對帳（reconciliation）部位（position）。每次檢查在每個金融商品（instrument）與帳戶的第一個此類成交（fill）處停止，因此每筆被拒絕的成交（fill）至少讓後備路徑延後一次檢查。若被跳過的成交（fill）稍後經由其他路徑（例如執行串流）套用，它可能加入合成修正，下一次部位（position）檢查會對帳（reconciliation）該差異。

沒有 `node` feature 時 manager 仍可用。獨立呼叫方可使用其個別輪詢方法並自行套用回傳的事件。獨立部位（position）輪詢直接回傳合成差異事件；節點另外加入權威成交（fill）恢復序列。

### 執行客戶端來源（execution-client origin）

**執行客戶端來源（execution-client origin）**是委託（order）與負責執行它的 client 之間的一次性寫入繫結（binding）。

來源會在下列情況記錄：

- 提交時由明確 client 指定，或由路由與 venue 驗證之後、傳輸之前選定的最終 client 指定。
- 啟動對帳（reconciliation）期間物化（materialize）非合成外部委託（external order）時，由回報該委託（order）的大量狀態（mass status）client 指定。
- 從 runtime venue 回報物化（materialize）外部委託（external order），且回報的帳戶恰好匹配一個處理該金融商品（instrument） venue 的已註冊 client 時。

來源可能在下列情況缺席：

- 在已解析來源開始持久化之前寫入的快取資料。
- runtime 回報無法以帳戶與金融商品（instrument） venue 唯一識別一個已註冊 client 的外部委託（external order）。
- 合成對帳（reconciliation）委託（order）。

內建快取後端會在傳輸前將已解析的來源排入持久化佇列。其寫入保持非同步，因此入列順序不保證來源在委託（order）抵達 client 之前已持久。

啟動時，每個 client 的大量狀態（mass status）會與快取的來源比對。client 回報的委託（order）預期繫結（binding）到同一個 client。

- **來源缺失**：記錄一則彙總警告，並與既有快取資料保持相容。
- **來源衝突**：記錄一則彙總棄用警告，並為相容性照常對帳（reconciliation）。未來的版本會將衝突以啟動錯誤拒絕。

見[啟動對帳（reconciliation）](../../../../docs/concepts/execution/reconciliation.md#startup-scenarios)情境中的來源各列。

這與[外部委託（external order）認領](../../../../docs/concepts/execution/reconciliation.md#external-order-creation)是分開的：認領把 venue 來源的委託（order）歸屬給某個 *strategy*；執行客戶端來源（execution-client origin）記錄委託（order）屬於哪個 *client*。

### 對帳（reconciliation）回報

執行引擎（execution engine）消費來自 live adapter 的四種對帳（reconciliation）回報變體。當快取中缺少對應委託（order）時，各變體有不同的正常角色。有明確界限的歷史可改用[僅委託（order）成交（fill）投影](../../../../docs/concepts/execution/reconciliation.md#order-only-fill-projection)。

| 變體                 | 用途                    | 缺少委託（order）時的行動                  |
| -------------------- | ----------------------- | ------------------------------------------- |
| `OrderStatusReport`  | 委託（order）狀態更新。 | 建立委託（order）並推斷任何回報的成交（fill）。 |
| `FillReport`         | 獨立成交（fill）。      | 建立市價委託（market order），再套用成交（fill）詮釋資料（metadata）。 |
| `OrderWithFills`     | 委託（order）狀態加成交（fill）。 | 建立委託（order）、套用成交（fill）並推斷殘餘量。 |
| `PositionStatusReport` | venue 部位（position）快照。 | 記錄回報；部位（position）仍由成交（fill）推導。 |

#### 各變體的使用時機

adapter 選擇與 venue 事件相符的變體：

- 當成交（fill）細節經由另一條串流送達時，對委託（order）生命週期更新使用 `OrderStatusReport`。
- 對有成交（fill）但沒有使用者層級委託（order）的 venue 主動平倉，使用 `FillReport`。
  Hyperliquid 的強制平倉（liquidation）遵循此模式。
- 當單一 venue 事件同時包含委託（order）狀態與其成交（fill）時，使用 `OrderWithFills`。
  Binance Futures 對交易所產生的 ADL（自動減倉）、強制平倉（liquidation）與結算委託（order）
  使用此變體。

### 快照新鮮度與成交修正（fill correction）

快照不得復原它所述狀態之後發生的成交（fill）。在串流事件之後收到快照，不代表快照較新：恢復期間 REST 請求與串流送達可能重疊。例如，一個請求可能觀察到已成交（fill）數量為零，接著串流送達一筆五單位的成交（fill），而較舊的回應最後才抵達。把該回應解讀為修正，會錯誤作廢（void）這五個單位。

快照修正需要區分：

- **早於某成交（fill）的快照**：其較低的已成交（fill）數量不能證明該成交（fill）已被作廢（void）。
- **涵蓋該成交（fill）並回報縮減的快照**：此縮減可能代表真正的成交修正（fill correction），由保留的成交（fill）歷史推導。
- **明確的 venue 成交（fill）作廢（void）事件**：依 [OrderFillVoided 合約](../../../../docs/concepts/events/order_fill_voided.md)處理，包含其識別、數量與排序檢查。它不依賴從快照總量推斷修正。

建立涵蓋關係時，時間戳的意義很重要：

- Derive adapter 回報的是委託（order）更新時間戳。
- Betfair 的 `matchedDate` 描述最後一筆匹配，而非快照或修正的時間。

回應抵達時間、相等的時間戳，或來自不同時鐘的時間戳，本身都無法證明快照涵蓋某成交（fill）。

把真正的修正誤判為過時，會讓本地已成交（fill）數量與曝險（exposure）高估，直到稍後的對帳（reconciliation）解決差異。反之，帶有誤導性較新時間戳的過時快照，若新鮮度檢查信任該時間戳，仍可能造成錯誤的作廢（void）。

即使快照不含伴隨交易（companion trades），執行引擎（execution engine）仍會將大量狀態（mass status）中已成交（fill）數量的減少，套用到保留的成交（fill）上。

**重疊的成交（fill）活動**：收集自 `ExecutionMassStatus.ts_init` 開始。當快取的成交（fill）或其作廢（void）帶有等於或晚於該界限的本地初始化時間戳時，引擎自動跳過該委託（order）快照。這會跳過該委託（order）回報的所有變更，包括狀態、數量與價格更新。

引擎仍會發布原始回報，並讓伴隨交易（companion trades）經正常去重處理。它不會將被跳過的快照排入佇列。一旦收集在快取成交（fill）活動之後開始，稍後的快照可以套用真正的修正。此跳過無需配置，也不會抑制明確的成交（fill）作廢（void）事件。

此保護適用於 `ExecutionEngine` 的 runtime 大量狀態（mass status）處理。啟動對帳（reconciliation）使用 `ExecutionManager`，不套用此時間戳界限。

為了 runtime 保護，adapter 必須在收集回報之前、以與成交（fill）事件相同的本地時鐘擷取大量狀態（mass status）時間戳。此界限防護重疊的本地活動，無法偵測收集開始時就已過時的 venue 狀態。

### 僅委託（order）成交（fill）投影

啟動對帳（reconciliation）期間，當金融商品（instrument）沒有範圍內的明確部位（position）回報時，有界的歷史成交（fill）不會改變部位（position）或投資組合（portfolio）。缺席不是一筆空倉（flat）回報。委託（order）仍會達到回報的狀態與已成交（fill）數量。

明確的部位（position）回報——開倉或空倉（flat）——是數量目標。引擎套用可用的成交（fill）、在已配置時產生差異，或讓部位（position）保持未解決。

此投影僅適用於對帳（reconciliation）恢復。原始回報仍可用。設定 `filter_position_reports` 會讓有界歷史成交（fill）變成僅委託（order），即使大量狀態（mass status）含有部位（position）回報。未宣告窗口的例外與保留成交（fill）規則，見[有界歷史安全性](../../../../docs/concepts/execution/reconciliation.md#bounded-history-safety)。

### 外部委託（external order）的建立

當回報引用快取中不存在的委託（order）時，引擎會建立**外部委託（external order）**。這涵蓋 venue 主動的 ADL、強制平倉（liquidation）或結算、由另一個行程下達的委託（order），以及本地尚未觀察到的委託（order）。

命名上區分了配置意圖與 live 所有權（ownership）狀態：

- `external_order_instrument_ids` 是可序列化的 strategy 配置意圖。它命名哪些金融商品（instrument）的外部委託（external order），應在該 strategy 註冊時指派給該 strategy。
- **外部委託（external order）認領**是一筆作用中的快取條目，將一個 `InstrumentId` 映射到一個 `StrategyId`。程式碼以 `external_order_claims` 稱呼這些作用中條目的集合。

live strategy 註冊時，會以 `register_external_order_claims` 物化（materialize）配置的金融商品（instrument） ID。此操作是加法且嚴格的：它拒絕重複的金融商品（instrument），也拒絕任何已有認領的金融商品（instrument）——包括同一 strategy 的認領。

strategy 方法 `set_external_order_instrument_ids(...)` 委派給快取操作 `set_external_order_claims`。此操作將其輸入視為該 strategy 完整的期望作用集。它可以保留或釋放該 strategy 的既有認領，並取得未認領的金融商品（instrument），但不能搶走另一個 strategy 的認領。

驗證會在改變快取之前涵蓋完整輸入，因此衝突會讓每筆既有認領保持不變。

`ExecutionManager` 與 `ExecutionEngine` 在處理外部回報時，從快取讀取同一份標準認領映射。它們將外部委託（external order）指派給：

- 回報之金融商品（instrument）的作用中認領所識別的 strategy。
- 作為預設後備的 `EXTERNAL` strategy。

作用中認領的更新因此無需協調訊息，即可對兩個元件可見。建立外部委託（external order）當下存在的認領決定指派。既有快取委託（order）保有已被指派的 `StrategyId`；改變認領不會重新指派它們。

要在 strategy 之間轉移金融商品（instrument），現任持有者必須先釋放，新的持有者才能認領。跨 strategy 的交接不是原子的。在釋放與取得之間處理的回報沒有作用中認領，會被指派給 `EXTERNAL`。

快取重置會保留作用中認領，讓已註冊的路由維持配置；退役 strategy 則會清除其認領。

外部委託（external order）在回報含有 `client_order_id` 時使用之，否則從 `venue_order_id` 衍生一個。引擎將該委託（order）加入快取、註冊其 venue 委託（order）ID，並發出適用的 `OrderAccepted`、`OrderFilled`、`OrderCanceled` 或 `OrderExpired` 事件。部位（position）隨後經由正常事件管線更新。

strategy 配置與 runtime 更新見[認領外部委託（external order）](../../../../docs/concepts/strategies.md#claiming-external-orders)。

### 縮減外部部位（position）

strategy 可以用 reduce-only 成交（fill），縮減 NETTING 下繼承的 `EXTERNAL` 庫存（inventory）。

#### 部位（position）選擇

既有的快取部位（position）連結保持權威。沒有快取連結時，reduce-only 成交（fill）會使用該 strategy 自己的開倉部位（position）（若存在）。若該部位（position）不存在或已關閉，引擎會尋找滿足以下所有條件的部位（position）：

- 屬於 `EXTERNAL` 且使用 NETTING。
- 在成交（fill）的反側開倉。
- 匹配成交（fill）的金融商品（instrument）與帳戶。

引擎只有在**恰好一個**部位（position）匹配時才選擇後備。成交（fill）數量不得超過該部位（position）的數量，但委託（order）的剩餘量可以更大。若不存在安全的後備，一筆其他方面有效的成交（fill）會更新委託（order），但既不開倉也不更新部位（position）。

#### 所有權（ownership）與事件

縮減成功後，引擎會將委託（order）連結到外部部位（position），讓之後的成交（fill）使用同一目標。該部位（position）保有 `EXTERNAL` 所有權（ownership）：

- `OrderFilled` 保有執行縮減之 strategy 的 ID，並識別外部部位（position）。
- `PositionChanged` 與 `PositionClosed` 使用 `EXTERNAL` strategy 的事件主題（topic）。

#### 連結縮減檢查

套用部位（position）經濟數字時，每筆連結的縮減必須匹配外部部位（position）的帳戶，並減少其開倉數量而不翻轉或重開（reopen）它。若某成交（fill）違反這些檢查，引擎會在**改變委託（order）或部位（position）之前**拒絕它。

[僅委託（order）成交（fill）投影](../../../../docs/concepts/execution/reconciliation.md#order-only-fill-projection)會繞過這些縮減檢查，因為它修復委託（order）歷史而不改變部位（position）。

## 對帳（reconciliation）配置

除非 `reconciliation` 設為 false，live 節點會為每個執行客戶端執行啟動對帳（reconciliation）。`reconciliation_lookback_mins` 參數控制它透過執行引擎（execution engine）回溯請求歷史的時間長度。啟動啟用與輪詢間隔屬於節點的 `LiveExecutionEngineConfig`；manager 接收用於對帳（reconciliation）決策的門檻、重試上限、過濾器與回看設定。

:::tip
`reconciliation_lookback_mins` 保持未設定，即可使用 adapter 文件記載的預設值。許多 adapter 會請求 venue 提供的最大執行歷史，其他 adapter 則使用有界預設，以配合 venue 的保留期限與請求限制。詳見所選 venue 的整合指南。
:::

:::warning
有界歷史窗口可能從開倉部位（position）的那筆成交（fill）之後才開始。部分 venue 也會過濾或捨棄較舊的執行資料。這不改變上面的部位（position）回報規則：明確回報仍是數量目標。
:::

所有即時交易（live trading）選項，見 `LiveExecutionEngineConfig` [API 參考](https://nautilustrader.io/docs/python-api-latest/config.html#nautilus_trader.live.LiveExecutionEngineConfig)。

### 委託（order）所有權（ownership）與標籤

每個 strategy 可將 `external_order_instrument_ids` 配置為其認領意圖：認領特定金融商品（instrument）的 venue 來源外部委託（external order）與物化（materialize）的對帳（reconciliation）活動。live strategy 註冊時會將該意圖物化（materialize）為作用中認領，strategy 可在 runtime 更換。這讓 strategy 在沒有快取狀態時，仍能恢復管理未成交委託（open order）與部位（position）。

外部委託（external order）的 strategy ID 與來源標籤，取決於其來源以及是否有 strategy 認領其金融商品（instrument）。已認領的委託（order）與成交（fill）使用認領者的 strategy ID，因此該 strategy 可以繼續管理恢復的狀態。

| 委託（order）來源                    | 未認領                        | 已認領                                 |
| ------------------------------------ | ----------------------------- | -------------------------------------- |
| venue 委託（order）                   | `EXTERNAL`，標籤 `VENUE`      | 認領的 strategy，無標籤                |
| 部位（position）對帳（reconciliation）委託（order） | `EXTERNAL`，標籤 `RECONCILIATION` | 認領的 strategy，標籤 `RECONCILIATION` |

:::tip
要在 strategy 中偵測未認領的外部委託（external order），檢查 `order.strategy_id.value == "EXTERNAL"`。無論歸屬為何，這些委託（order）仍參與部位（position）追蹤與投資組合（portfolio）計算。歷史成交（fill）在適用時仍遵循[有界歷史安全性](../../../../docs/concepts/execution/reconciliation.md#bounded-history-safety)規則。
:::

### 提交恢復

`submission_recovery_policy` 預設為 `ResolveLocally`。選擇 `RetainUnresolved` 會啟用：

- 提交識別追蹤。
- 耗盡診斷。
- 將提交的恢復預算保留到確認（acknowledgement）為止。

已耗盡且未確認（acknowledgement）的提交保持未解決，並停止進一步的自動逐委託（order）恢復查詢。client 也可以獨立於配置的政策要求此保護。Polymarket 會自動啟用此保護。

保留的提交也影響[節點關閉結果](../../../../docs/concepts/live.md#submission-recovery-at-shutdown)。Rust 的 `LiveNode::stop` 與 `run`，以及託管執行（hosted runs），會在 `delay_post_stop` 界限上提交恢復仍不完整時，於清理（teardown）後回報未解決的客戶端委託（order）ID（client order ID）。這包括未明確選擇加入的 Polymarket。耗盡診斷與成功的清理（teardown），不代表 venue 端結果或部位（position）空倉（flat）。

#### 耗盡診斷

啟用追蹤後，原生 `LiveNode` 會在某個未確認（acknowledgement）的提交觸及既有恢復上限時，在 `reconciliation.SubmissionRecoveryExhausted` 上發布 `SubmissionRecoveryExhausted`。它在處理完對帳（reconciliation）事件之後發布，每個被追蹤的提交一次。

該診斷攜帶原始提交識別、恢復來源、檢查次數與事件時間戳。它不是委託（order）事件，也不代表 venue 端結果。

#### 恢復預算

在確認（acknowledgement）之前派發的取消或修改，共享該提交剩餘的恢復預算。重複註冊與缺少委託（order）的記帳，都不能重啟該預算。確認（acknowledgement）會終結預算，而不將恢復轉移給重疊的命令。

確認（acknowledgement）之後派發的命令，即使其待定事件尚未抵達，也會在派發時啟動自己的在途（in-flight）檢查。它沿用既有的命令清理規則。例如，一筆 `PARTIALLY_FILLED` 委託（order）狀態回報，會在兩種政策下停止待定取消的逾時。該清理規則不適用於獨立成交（fill）回報。

沒有提交追蹤時（`ResolveLocally` 且無 client 要求的保留），命令派發會展開全新的恢復預算，而原生成交（fill）或 `Triggered` 事件不會終結待定命令的逾時。

#### 確認（acknowledgement）

一筆帶 venue 委託（order）ID、彼此匹配的 `Submitted` 回報，會終結原始提交的恢復。進來的回報與大量或定向查詢的回應，使用相同的確認檢查。一筆已套用、帶 venue 身分的 `OrderUpdated` 也確認該提交；不帶 venue 身分的本地更新則否。

登錄表（registry）讓提交識別在後續活動中延續：

- **已確認（acknowledgement）的提交**：僅由回報構成的確認會被記住——包括尚未註冊恢復的快取委託（order）——因此重複的提交註冊無法重啟逾時。缺少委託（order）的記帳不會再次註冊已確認（acknowledgement）的提交。
- **已耗盡的提交**：其識別留在登錄表（registry）中，直到 venue 證據解決它。重複註冊與取消或修改的派發，都不能重啟其自動恢復。

之後的命令不會產生提交耗盡診斷。

#### 註冊

- **live 節點**：`LiveNode` 會在派發前自動註冊提交識別，並套用 client 要求的保留。
- **直接呼叫 `ExecutionManager` 者**：為提交使用 `register_submission`。`register_inflight` 只啟動命令恢復，不會從快取推斷提交識別。直接託管 manager 的主程式必須選擇 `RetainUnresolved`，或先與其 client 執行 `check_open_orders`，才能依賴在途（in-flight）檢查中 client 要求的保留。

#### 恢復上限

既有的上限與覆蓋檢查仍然適用：

- **在途（in-flight）檢查**：`inflight_check_retries` 計算檢查次數。上限 `N` 允許在耗盡前進行 `N - 1` 次中繼委託（order）查詢。
- **缺少委託（order）檢查**：使用 `open_check_missing_retries`，且在回報耗盡之前，需要已完成且匹配的 client 覆蓋，加上一次成功且未找到委託（order）的定向查詢。失敗或延後的定向查詢不會產生該診斷。

### 金融商品（instrument）可用性

adapter 解析對帳（reconciliation）回報時需要金融商品（instrument），因此回報引用的每個金融商品（instrument）都必須已載入。adapter 不會在對帳（reconciliation）期間從 venue 擷取缺少的金融商品（instrument）。

金融商品（instrument）範圍來自 adapter 的 provider 配置而非引擎。`InstrumentProviderConfig.load_ids` 決定 adapter 持有哪些金融商品（instrument），而 `reconciliation_instrument_ids` 只在 adapter 產出回報後才過濾它們。

位於明確 `load_ids` 範圍之外的金融商品（instrument）回報屬預期情況：它們會以 debug 級別丟棄，因此範圍限定在單一金融商品（instrument）的節點，不會對 venue 其餘部分發出雜訊。範圍內的金融商品（instrument）無法解析則代表有問題——無論它是明列於 `load_ids` 或被 `load_all=True` 涵蓋——而結果取決於回報描述的內容：

- 未成交委託（open order）或部位（position）回報會使對帳（reconciliation）失敗，因此系統不會啟動。無法定價的 live 部位（position）絕不會被靜默丟棄。
- 已關閉或歷史紀錄則記錄警告而不中止啟動。當 adapter 宣告有界歷史時，該紀錄還會將回報集標記為不完整，套用[有界歷史安全性](../../../../docs/concepts/execution/reconciliation.md#bounded-history-safety)規則。到期結算經常讓較舊成交（fill）仍引用的金融商品（instrument）除名。

## 對帳（reconciliation）程序

所有 adapter 執行客戶端都遵循相同的對帳（reconciliation）程序，呼叫三個方法產生執行大量狀態（mass status）：

- `generate_order_status_reports`
- `generate_fill_reports`
- `generate_position_status_reports`

```mermaid
flowchart TD
    Start[Startup Reconciliation] --> Fetch[Fetch venue reports<br/>orders, fills, positions]
    Fetch --> Dedup[Deduplicate reports<br/>log warnings for duplicates]
    Dedup --> Orders[Order Reconciliation<br/>align order states, generate missing events]
    Orders --> Fills[Fill Reconciliation<br/>verify fills, generate missing OrderFilled events]
    Fills --> Pos[Position Reconciliation<br/>compare net positions per instrument]
    Pos --> Match{Positions<br/>match venue?}
    Match -->|Yes| Done[Reconciliation complete<br/>system ready for trading]
    Match -->|No| Gen[Generate missing orders<br/>strategy: EXTERNAL, tag: RECONCILIATION]
    Gen --> Recovered{In-scope reports match<br/>within tolerances?}
    Recovered -->|Yes| Done
    Recovered -->|No| Abort[Startup fails<br/>actors and strategies do not start]
```

這些回報代表外部現實。程序依圖示順序處理它們，讓每次部位（position）檢查都建立在已對帳（reconciliation）的委託（order）與成交（fill）狀態之上。

### 大量狀態（mass status）歷史合約

`ExecutionMassStatus` 可宣告其歷史回報的溯源（provenance）：

- `lookback_start=None` 表示 adapter 未宣告明確的時間下界。
- `lookback_start=Some(timestamp)` 表示歷史委託（order）與成交（fill）回報不含該時間戳之前的 venue 活動。
- `reports_complete=true` 表示解讀該有界歷史所需的每個委託（order）、成交（fill）與部位（position）來源都已完成，且所有必要紀錄都成功映射。

歷史來源失敗時，adapter 仍可回傳權威的作用中委託（order）與部位（position）回報。它會將大量狀態（mass status）標記為不完整，以記錄缺少的歷史。不完整不妨礙從明確部位（position）回報恢復。

### 回報去重

- 對批次內的委託（order）回報去重並記錄警告。
- 將重複的 trade ID 記錄為警告以供調查。
- 部位（position）回報與較早回報僅在 `report_id` 與 `ts_init` 不同時，在啟動驗證與持續部位（position）檢查中只計一次，並為每筆重複記錄一則警告。任何其他欄位（包括 `ts_last`）不同的回報，則分別計數。

### 委託（order）對帳（reconciliation）

- 產生並套用事件，將委託（order）從快取狀態移到當前狀態。
- 對無法辨識的客戶端委託（order）ID（client order ID），或缺漏客戶端委託（order）ID（client order ID）的回報，產生外部委託（external order）事件。

### 成交（fill）對帳（reconciliation）

- 為缺少的交易回報推斷 `OrderFilled` 事件。
- 以基於容差（tolerance）的價格與手續費比較，驗證成交（fill）回報資料一致性。
- 捨棄既無委託（order）回報也無快取委託（order）的成交（fill）群組，並為每個大量狀態（mass status）對被捨棄的群組記錄一則彙總警告。成交（fill）帶有 `venue_position_id` 的群組另行處理：`generate_missing_orders` 啟用時，引擎從該群組建立已成交（fill）的委託（order）；停用時則跳過。

### 事件排序

啟動對帳（reconciliation）會依時間順序套用它所產生的委託（order）與成交（fill）事件：

- 成交（fill）依事件時間套用：`FillReport.ts_event` 的 venue 執行時間，或推斷成交（fill）採用回報的 `ts_last`。
- 每個 venue 委託（order）的其他事件（例如其接受），不晚於該 venue 委託（order）之後最早跟隨的成交（fill）套用。若 venue 回報最後更新時間、或 adapter 使用本地時間，回報的接受可能晚於該委託（order）自身的成交（fill）；委託（order）仍會在其成交（fill）套用之前被接受。
- 不同 venue 委託（order）的事件保有各自的時間，包括與取代它的委託（order）共用同一客戶端委託（order）ID（client order ID）的被取代委託（order）。

只有事件套用時順序才改變；每個事件保有回報的時間戳。

### 部位（position）對帳（reconciliation）

- 以帳戶的數量容差（tolerance），將每個帳戶與金融商品（instrument）的淨部位（position），與 venue 部位（position）回報比對。
- 當委託（order）對帳（reconciliation）後留下的部位（position）與 venue 不同時，產生外部委託（external order）事件。
- 當 `generate_missing_orders` 啟用（預設 True）時，產生帶 strategy ID `EXTERNAL` 與標籤 `RECONCILIATION` 的委託（order）來對齊差異。
- 當同一帳戶與金融商品（instrument）的 NETTING 所有權（ownership）分裂於多個 strategy 時記錄警告，因為 venue 部位（position）回報是帳戶層級的淨部位（position）。

#### 合成委託（order）

對帳（reconciliation）產生帶已知價格的合成 MARKET 委託（order）回報與成交（fill）：

- 從空倉（flat）開倉，使用回報的 `avg_px_open`。
- 增加既有部位（position），使用以回報進場平均為目標的計算價格。
- 減少既有部位（position），使用回報的進場平均，回報省略時退回快取平均。縮減不改變剩餘部位（position）的進場平均。
- 平倉到空倉（flat），使用快取的進場平均。
- 翻轉方向時，先關閉快取部位（position），再以回報的進場平均開倉回報的部位（position）。

回報若標記其平均，會改變其中某些價格。見[回報進場均價](../../../../docs/concepts/execution/reconciliation.md#reported-entry-averages)。

引擎會跳過在金融商品（instrument）數量精度下捨入為零的數量差異。啟動驗證仍會以帳戶的數量容差（tolerance）檢查剩餘差異。

#### 重放成交（fill）

對帳（reconciliation）可以從 venue 部位（position）回報開倉部位（position）。該部位（position）保持開倉期間，同一金融商品（instrument）與帳戶、`ts_event` 較早的成交（fill）回報，會更新其委託（order）但不更新部位（position）——回報已包含那些執行。因此，重啟後重送它們的 venue（例如 Interactive Brokers TWS）不會讓部位（position）翻倍。該金融商品（instrument）與帳戶沒有此類開倉部位（position）時，較早的成交（fill）仍會套用。

此保護有以下已知缺口：

- **對帳（reconciliation）窗口**：合成開倉成交（fill）攜帶對帳（reconciliation）時間而非回報時間。因此，落在部位（position）回報查詢與對帳（reconciliation）之間的真實成交（fill），也會保持在部位（position）之外。持續部位（position）檢查只有在以 `generate_missing_orders` 啟用執行時，才會對齊它。
- **開倉委託（order）清除（purge）**：此保護需要合成開倉委託（order）存在於快取。啟用已關閉委託（order）的清除（purge）時，`purge_closed_orders_buffer_mins` 若短於 venue 的重放延遲，會先移除它。
- **綁送成交（fill）**：與委託（order）狀態回報綁送抵達的成交（fill），繞過此保護。

被保持在部位（position）之外的成交（fill）只留在其委託（order）上，如同[僅委託（order）成交（fill）投影](../../../../docs/concepts/execution/reconciliation.md#order-only-fill-projection)，並有以下影響：

- **事件儲存（event store）還原**：從事件儲存（event store）還原快取，會將該成交（fill）套用到部位（position），因此還原後的部位（position）可能高估 venue 數量。
- **成交（fill）作廢（void）**：針對該成交（fill）的 venue 作廢（void）會被拒絕，因此其委託（order）保持已成交（fill）。
- **鎖定餘額**：被該成交（fill）關閉的未成交委託（open order），會保留其鎖定餘額，直到該金融商品（instrument）與帳戶的下一個委託（order）事件。
- **部位（position）檢查**：若對帳（reconciliation）後的部位（position），在持續部位（position）檢查對齊它之前已關閉，之後的檢查會在該成交（fill）處停止。它們會等到自該成交（fill）首次套用失敗起經過 `position_check_threshold_ms`，再合成地對齊部位（position）。

#### 啟動部位（position）驗證

套用啟動回報之後，live 節點會對快取檢查每筆**範圍內的明確部位（position）回報（包括空倉（flat）回報）**。未解決的部位（position）會在 actor 或 strategy 的 `on_start` **之前**停止啟動。錯誤會指出帳戶、金融商品（instrument）、venue 數量與恢復失敗。

| 部位（position）情況                            | 快取識別                  | 數量要求                  |
| ----------------------------------------------- | ------------------------- | ------------------------- |
| 帶 venue 部位（position）ID 的 HEDGING            | 精確的 venue 部位（position）ID | 精確數量            |
| 帶或不帶 venue 部位（position）ID 的 NETTING      | 帳戶與金融商品（instrument） | 在帳戶容差（tolerance）內 |
| 不帶部位（position）ID 的淨回報                   | 帳戶與金融商品（instrument） | 在帳戶容差（tolerance）內 |

venue 同時回報多頭與空頭部位（position）時，兩側的總量也必須匹配；僅淨數量相等並不足夠。超出帳戶容差（tolerance）的殘餘差異保持未解決，即使在金融商品（instrument）數量精度下捨入為零。容差（tolerance）內的差異保持可接受，包括接近零的微小殘差。

對帶回報 `avg_px_open` 的開倉部位（position），啟動還會以成交（fill）調整的相對容差（tolerance）0.01% 檢查進場平均。平均進場價格可能落在金融商品（instrument）價格 tick 之間，比較不會將它們捨入到金融商品（instrument）價格精度。

NETTING 回報對每個回報側使用數量加權的進場平均。若某側跨越多筆回報，所有貢獻的回報都必須提供平均，才能確立該側的價格目標。回報可以跳過此檢查或放寬其容差（tolerance），見[回報進場均價](../../../../docs/concepts/execution/reconciliation.md#reported-entry-averages)。

僅數量匹配，不能解決回報進場價格的不匹配。數量已匹配時，部位（position）對帳（reconciliation）不會只為了改變進場平均而產生修正；剩餘的價格不匹配會使啟動失敗。修正數量時，若修正後的平均仍超出容差（tolerance），啟動同樣失敗。合成恢復不會建立歷史的已實現損益（PnL）。

#### 回報進場均價

`PositionStatusReport` 的兩個欄位，告訴對帳（reconciliation）如何解讀 `avg_px_open`。其預設值保持上述行為。

- `avg_px_open_reconciliation`：`MATCH`（預設）將該平均與快取進場平均比較，並以之為合成成交（fill）定價。`OPENING_ONLY` 標記以不同方法算出的平均，例如剩餘的 FIFO 批次（lots）。部位（position）一旦被縮減，此平均與快取的數量加權平均不同是正當的。
- `avg_px_open_precision`：venue 對該平均捨入或截斷時保留的小數位數。未設定時，比較不加入任何寬限（allowance）。

| 平均的用途                       | `OPENING_ONLY`                            | 已設定 `avg_px_open_precision`                            |
| -------------------------------- | ----------------------------------------- | --------------------------------------------------------- |
| 啟動進場價格檢查                 | 該側跳過。數量檢查仍適用。                | 在 0.01% 加該側最粗精度一個單位之內通過。                  |
| 成交（fill）調整匹配             | 僅比對數量，因此價格差異保留真實成交（fill）。 | 使用相同的價格寬限（allowance）。數量仍必須精確匹配。  |
| 從空倉（flat）開倉或翻轉方向           | 使用回報平均。                            | 使用回報平均。                                             |
| 增加或減少部位（position）       | 使用快取平均。                            | 已與回報匹配時使用快取平均。                               |

對 `OPENING_ONLY`，從空倉（flat）開倉包含[成交（fill）調整](../../../../docs/concepts/execution/reconciliation.md#fill-adjustment)在部分窗口之前加入的合成開倉成交（fill）。標記精度的回報，在兩個條件成立時以窗口成交（fill）的平均為該成交（fill）定價：窗口部位（position）必須與回報同側，且其平均必須已與回報匹配。任一條件失敗時，該成交（fill）使用預設價格。

一筆 `OPENING_ONLY` 回報會讓它整側無法比較，因為該側的加權平均會混合方法。以快取平均為既有部位（position）的變動定價，可保持其進場平均，且縮減時不會入帳任何合成的交易損益（PnL）。沒有快取平均時，合成成交（fill）退回回報平均。

#### 恢復前提與過濾器

在空快取中，從一筆沒有委託（order）或成交（fill）歷史的回報建立部位（position），需要 `avg_px_open`。引擎不會憑空捏造進場價格。

- **缺少委託（order）產生**：停用 `generate_missing_orders` 不會繞過啟動驗證。
- **回報範圍**：部位（position）回報與金融商品（instrument）過濾器仍然適用；被排除的回報不檢查。
- **停用對帳（reconciliation）**：停用對帳（reconciliation）會完全跳過此檢查。

### 成交（fill）調整

引擎可分析零軸穿越（zero-crossing）、移除已關閉生命週期，並在回報的成交（fill）無法解釋當前 venue 部位（position）時，產生一筆合成成交（fill）。

以下條件約束成交（fill）調整：

- 已宣告的 `lookback_start` 不會跳過調整。
- 沒有回報 `avg_px_open` 時，引擎會保留原始的委託（order）與成交（fill），而不為合成成交（fill）調整捏造價格。
- 設定 `filter_position_reports` 會對已宣告與未宣告的窗口，都跳過成交（fill）調整。

成交（fill）調整使用以下術語：

- **零軸穿越（zero-crossing）**：部位（position）數量穿越零（FLAT），標記生命週期邊界。
- **生命週期**：兩次零軸穿越（zero-crossing）之間的成交（fill）序列，代表一個開倉-平倉週期。
- **合成成交（fill）**：代表缺少活動的計算成交（fill）回報，定價以達到正確的平均部位（position）。
- **容差（tolerance）**：成交（fill）調整使用 0.0001（0.01%）的相對進場價格容差（tolerance），以吸收微小的計算差異。啟動驗證使用相同的價格容差（tolerance），以及帳戶自身的數量容差（tolerance）。設定 `avg_px_open_precision` 的回報，會在價格容差（tolerance）上加上該精度的一個單位。

`generate_missing_orders` 停用時，引擎仍會處理原始 venue 委託（order）回報。當前生命週期能解釋 venue 部位（position）時，它會過濾已完成的生命週期，但不會新增或取代合成回報來讓成交（fill）窗口對齊 venue 部位（position），也不會為沒有委託（order）回報的成交（fill）群組物化（materialize）委託（order）。

對歷史截斷的 adapter，仍應透過[大量狀態（mass status）歷史合約](../../../../docs/concepts/execution/reconciliation.md#mass-status-history-contract)宣告。宣告記錄了溯源（provenance），但不授權讓一筆明確部位（position）回報保持未匹配。

### 有界歷史安全性

**明確的部位（position）回報**對該部位（position）是權威的，無論開倉或空倉（flat）。引擎不是在對帳（reconciliation）容差（tolerance）內對齊該回報，就是失敗封閉（fail closed）。它不會重放有界窗口，來決定該回報是否權威。

引擎會套用可用的委託（order）與成交（fill），且預設產生到達該回報所需的委託（order）與成交（fill）。停用 `generate_missing_orders` 不容許差異留下。

該金融商品（instrument）沒有範圍內的明確部位（position）回報時，有界成交（fill）不開倉、不平倉、也不改變部位（position），也不更新投資組合（portfolio）經濟數字。委託（order）仍會達到回報的狀態與已成交（fill）數量。原始對帳（reconciliation）回報仍可用。

為相容，未宣告 `lookback_start` 的大量狀態（mass status），在沒有部位（position）回報時仍可套用歷史成交（fill）。此例外不把缺少回報當作空倉（flat）。保留成交（fill）的去重與較舊生命週期的投影，在兩條路徑上都繼續適用。

帶有明確 `venue_position_id` 的回報，遵循部位（position）專屬的對帳（reconciliation）路徑，不需要 NETTING 生命週期推斷。

### 失敗處理

- 個別來源失敗後，adapter 仍可保留成功的回報分支。明確有界的大量狀態（mass status）必須將結果標記為不完整。不完整否決不了明確的部位（position）回報；沒有明確部位（position）回報的有界成交（fill），不改變部位（position）。
- 早於委託（order）狀態回報送達的成交（fill）回報，會被延後直到委託（order）狀態可用。

#### 手續費失敗

依 [adapter 合約](../../../../docs/developer_guide/adapters.md#commission-failure-handling)，無法計算或表示的 adapter 成交（fill）手續費，會使回報請求失敗。adapter 不會丟棄該成交（fill），也不會以零或通用公式取代其手續費。啟動會在套用該客戶端的大量狀態（mass status）前停止。

當引擎要求負責的執行客戶端計算推斷成交（fill）的手續費時，失敗會使推斷數量與相依的終態轉移延後，直到稍後的對帳（reconciliation）週期成功。同一回報集中有效的明確成交（fill）仍可套用。對外部委託（external order），引擎會在將委託（order）加入快取或發布其初始事件前先解析手續費，因此失敗會延後整筆外部委託（external order）。無法連上的負責執行客戶端，會有相同的失敗封閉（fail closed）結果。

套用其他方面成功的大量狀態（mass status）時，推斷成交（fill）手續費的失敗本身不會中止啟動。但若有範圍內的明確部位（position）回報保持未解決，啟動仍會失敗；否則未解決的工作保持擱置，等待稍後的對帳（reconciliation）週期。

若啟動對帳（reconciliation）因其他原因失敗，系統會記錄錯誤且不啟動。

## runtime 檢查

啟動對帳（reconciliation）完成後，持續對帳（reconciliation）隨即開始。它會：

- 監控在途（in-flight）委託（order）是否出現超過配置門檻的延遲。
- 依配置間隔與 venue 對帳（reconciliation）未成交委託（open order）。
- 依配置間隔與 venue 檢查部位（position）狀態。
- 將內部 *own* order book 與 venue 的公共 book 稽核比對。

`reconciliation_startup_delay_secs` 參數在啟動對帳（reconciliation）完成*之後*再加入延遲，給系統時間穩定。各項檢查的結果見[runtime 情境](../../../../docs/concepts/execution/reconciliation.md#runtime-scenarios)。

### 在途（in-flight）檢查

在途（in-flight）檢查器在耗盡配置的重試後，如下解析逾時的委託（order）——除非該委託（order）從未被接受，且提交保留適用：

- `SUBMITTED`：以原因 `INFLIGHT_TIMEOUT` 駁回（rejected）該委託（order）。
- `PENDING_CANCEL` 或 `PENDING_UPDATE`：將該委託（order）解析為 `CANCELED`。

對從未被接受的委託（order），`SubmissionRecoveryPolicy::RetainUnresolved` 要求保留；Polymarket 無論配置的政策為何，也要求保留。保留會停止自動的逐委託（order）恢復查詢，同時允許稍後的 venue 證據解決該委託（order）。保留規則見[提交恢復](../../../../docs/concepts/execution/reconciliation.md#submission-recovery)。

[終態對帳（reconciliation）溯源（provenance）](../../../../docs/concepts/execution/policies.md#terminal-reconciliation-provenance)區分本地政策解析與 venue 回報的結果。

### 委託（order）一致性檢查

下表適用於快取狀態與 venue 狀態不同時。缺少未成交委託（open order）回報本身並不能證明待定修改或取消的結果，因此這些檢查讓這些狀態保持未解決，直到另一項檢查能判定 venue 狀態。

:::info[完整歷史檢查]
*Not found*（找不到）各列僅適用於完整歷史模式（`open_check_open_only=False`）；預設為僅未成交委託（open-only）模式。提交保留在此也適用：政策或其 client 要求保留時，未確認（acknowledgement）的 `SUBMITTED` 委託（order）保持未解決。
:::

| 快取狀態          | venue 狀態   | 解析            | 理由                                                       |
| ----------------- | ------------ | --------------- | ----------------------------------------------------------- |
| `SUBMITTED`       | *Not found*  | `REJECTED`      | 委託（order）從未被 venue 確認（例如在網路錯誤中遺失）。   |
| `ACCEPTED`        | *Not found*  | `REJECTED`      | 委託（order）不存在於 venue，很可能從未成功下單。           |
| `ACCEPTED`        | `CANCELED`   | `CANCELED`      | venue 取消了委託（order）（使用者操作或 venue 主動）。      |
| `ACCEPTED`        | `EXPIRED`    | `EXPIRED`       | 委託（order）在 venue 到達 GTD 到期。                      |
| `ACCEPTED`        | `REJECTED`   | `REJECTED`      | venue 在初始接受後駁回（rejected）（罕見但可能）。          |
| `PENDING_UPDATE`  | *Not found*  | *Unresolved*    | 修改結果仍未知。                                             |
| `PENDING_CANCEL`  | *Not found*  | *Unresolved*    | 取消結果仍未知。                                             |
| `PARTIALLY_FILLED` | `CANCELED`  | `CANCELED`      | 委託（order）在 venue 被取消，成交（fill）保留。            |
| `PARTIALLY_FILLED` | *Not found* | `CANCELED`      | 委託（order）不存在但曾有成交（fill）（會對帳（reconciliation）成交（fill）歷史）。 |

#### 僅未成交委託（open-only）模式

venue「open orders」端點設計上就排除已關閉委託（order），因此無法區分缺少的委託（order）與最近才關閉的委託（order）。當缺少委託（order）的檢查無法證明最終 venue 狀態時，待定取消／更新的委託（order）保持未解決。

#### 近期委託（order）保護

引擎會跳過最後事件落在 `open_check_threshold_ms` 窗口內之委託（order）的對帳（reconciliation）。這能避免 venue 仍在處理時，因競爭情況（race condition）產生的誤判。

#### 定向查詢防護

套用終態「找不到」解析之前，引擎會對 venue 發出一次單一委託（order）查詢。這能捕捉大量查詢限制或時序延遲造成的漏判。

#### 已完成委託（order）

在 venue「找不到」的 `FILLED` 委託（order）會被靜默忽略。venue 通常會將已完成委託（order）從查詢結果中剔除。

### 部位（position）檢查

部位（position）檢查對每個金融商品（instrument）與帳戶使用獨立的重試計數器。部位（position）比對成功會清除計數器，而反覆未解決的差異會停止該配對地主動對帳（reconciliation），直到差異消除。

若 venue 部位（position）查詢失敗，引擎會在該週期跳過該 venue 的快取部位（position），而不是把缺少回報當作空倉（flat）。

### 重試協調

在途（in-flight）迴圈會對每筆委託（order）依 `inflight_check_retries` 遞增自身的重試計數，並將該值鏡射到缺少委託（order）的追蹤。未成交委託（open order）迴圈則依 `open_check_missing_retries` 遞增缺少委託（order）的計數。兩個迴圈各套用各自的上限；任一設定都不會自動覆蓋另一個。

當未成交委託（open order）迴圈耗盡重試時，引擎會發出一次定向 `GenerateOrderStatusReport` 探測——在套用終態、或讓模糊的待定取消／更新保持未解決之前。若 venue 回傳該委託（order），對帳（reconciliation）繼續並清除缺少委託（order）的追蹤。若待定狀態仍未解決，引擎也會重置在途（in-flight）計數，再於配置門檻後重新檢查。

當 `RetainUnresolved` 或已註冊的 client 要求保留時，未被確認（acknowledgement）的被追蹤提交，會保有原始的在途（in-flight）預算而不是重置它。反覆的缺少委託（order）檢查，無法延後該預算的耗盡。耗盡會讓未解決的提交留下，而不產生合成終態事件。

### 單一委託（order）查詢節流（throttling）

引擎透過 `max_single_order_queries_per_cycle` 限制每週期的單一委託（order）查詢數。剩餘的委託（order）延後到下一週期。`single_order_query_delay_ms` 將連續查詢拉開間隔以避免速率限制。這能處理橫跨數百筆委託（order）的大量查詢失敗，而不會壓垮 venue API。

## 常見對帳（reconciliation）情境

以下各表涵蓋啟動對帳（reconciliation）（大量狀態（mass status））、runtime 檢查（在途（in-flight）委託（order）檢查、未成交委託（open order）輪詢、own books 稽核）、成交（fill）調整與有界歷史。

### 啟動對帳（reconciliation）

| 情境                                     | 說明                                                            | 系統行為                                                       |
| ---------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------------- |
| **委託（order）狀態差異**                | 本地狀態與 venue 不同（例如本地 `SUBMITTED`、venue `REJECTED`）。 | 更新本地委託（order）以符合 venue 狀態，並發出缺少的事件。       |
| **漏掉的成交（fill）**                   | 完整的 venue 歷史包含引擎漏掉的成交（fill）。                    | 產生缺少的 `OrderFilled` 事件並套用其經濟數字。                 |
| **多筆成交（fill）**                     | 完整且連貫的回報集，包含某委託（order）的多筆成交（fill）。      | 依事件順序重構回報的成交（fill）歷史。                           |
| **不完整的有界歷史**                     | 必要的委託（order）、成交（fill）或部位（position）來源失敗或無法映射。 | 對齊明確部位（position）回報，或讓它保持未解決。沒有回報的成交（fill）保持僅委託（order）。 |
| **模糊的有界生命週期**                   | 有界回報無法證明單一連貫的 NETTING 部位（position）轉移。        | 明確部位（position）回報仍是數量目標。沒有回報的成交（fill）保持僅委託（order）。 |
| **外部委託（external order）**           | 委託（order）存在於 venue 但不在本地快取。                      | 以 strategy ID `EXTERNAL` 與標籤 `VENUE` 建立未認領委託（order）。 |
| **缺少 client 來源**                     | 大量狀態（mass status）中的快取委託（order）沒有記錄執行客戶端來源（execution-client origin）。 | 記錄一則含計數與樣本 ID 的彙總警告。對回報的 client 進行對帳（reconciliation）。 |
| **client 來源衝突**                      | 快取委託（order）的來源與提供回報的 client 不同。               | 記錄一則彙總棄用警告。相容期間內對帳（reconciliation）照常進行。 |
| **部分成交（fill）後取消**               | 委託（order）部分成交（fill）後被 venue 取消。                  | 更新狀態為 `CANCELED`，保留成交（fill）歷史。                    |
| **成交（fill）資料不同**                 | venue 回報的成交（fill）價格／手續費與快取不同。                | 保留快取資料，記錄差異。                                         |
| **被過濾的委託（order）**                | 透過配置標記為過濾的委託（order）。                              | 依 `filtered_client_order_ids` 或金融商品（instrument）過濾器跳過。 |
| **無法解析的金融商品（instrument）**     | 回報引用了範圍內但 adapter 未載入的金融商品（instrument）。      | 對未成交委託（open order）與部位（position）回報使啟動失敗；其他情況記錄警告並將有界歷史標記為不完整。 |
| **成交（fill）手續費失敗**               | adapter 建立回報時，無法表示必要的成交（fill）手續費。           | 使大量狀態（mass status）產生失敗，並在套用該客戶端回報前中止啟動。 |
| **推斷成交（fill）手續費失敗**           | 負責的執行客戶端無法計算必要的手續費。                           | 延後推斷工作；外部委託（external order）保持不存在，而有效的明確成交（fill）仍可套用。 |
| **重複的委託（order）回報**              | 多筆委託（order）共用同一識別碼。                                | 去重並記錄警告。                                                 |
| **部位（position）數量不符（多頭）**     | 內部多頭部位（position）與 venue 不同（例如 100 對 150）。       | 當 `generate_missing_orders=True` 時，以計算價格產生 BUY 市價委託（market order）。 |
| **部位（position）數量不符（空頭）**     | 內部空頭部位（position）與 venue 不同（例如 -100 對 -150）。     | 當 `generate_missing_orders=True` 時，以計算價格產生 SELL 市價委託（market order）。 |
| **部位（position）縮減**                 | venue 部位（position）小於內部（例如內部多頭 150、venue 多頭 100）。 | 以計算價格產生反向市價委託（market order）。                      |
| **部位（position）方向翻轉**             | 內部部位（position）與 venue 相反（例如內部多頭 100、venue 空頭 50）。 | 產生市價委託（market order）以平掉內部並建立外部部位（position）。 |
| **內部對帳（reconciliation）委託（order）** | 為對齊部位（position）差異而產生的委託（order）。             | 標籤 `RECONCILIATION`。有配置時使用認領；否則 `EXTERNAL`。        |

### runtime 情境

| 情境                             | 說明                                        | 系統行動                                        |
| -------------------------------- | -------------------------------------------- | ------------------------------------------------ |
| **在途（in-flight）提交逾時**    | `SUBMITTED` 在重試耗盡後仍未確認。           | 以 `INFLIGHT_TIMEOUT` 解析為 `REJECTED`。        |
| **在途（in-flight）取消／更新逾時** | `PENDING_CANCEL` 或 `PENDING_UPDATE` 超過重試次數。 | 透過對帳（reconciliation）解析為 `CANCELED`。 |
| **未成交委託（open order）檢查差異** | 週期輪詢偵測到 venue 狀態變動。          | 確認狀態並套用轉移。                             |
| **部位（position）檢查差異**     | 週期輪詢偵測到部位（position）不符。         | 在符合資格時產生對帳（reconciliation）事件。     |
| **手續費建構失敗**               | 必要的成交（fill）手續費無法表示。           | 將受影響的工作延後到稍後週期。                   |
| **own books 稽核不符**           | own order book 與 venue 公共 book 出現分歧。 | 稽核並記錄不一致。                                |

在途（in-flight）逾時各列，不適用於政策或其 client 要求提交保留時未被確認（acknowledgement）的委託（order）。該委託（order）保持未解決。見[在途（in-flight）檢查](../../../../docs/concepts/execution/reconciliation.md#in-flight-checks)。

### 成交（fill）調整情境

這些情境適用於大量狀態（mass status）無論是否宣告 `lookback_start`：

| 情境                             | 說明                                            | 系統行為                                        |
| -------------------------------- | ------------------------------------------------ | ------------------------------------------------ |
| **完整生命週期**                 | 從開倉到當前狀態的所有成交（fill）都被捕捉。    | 不調整。                                         |
| **不完整的單一生命週期**         | 回報缺少開倉成交（fill），且無零軸穿越（zero-crossing）。 | 以計算價格加入一筆合成開倉成交（fill）。   |
| **多個生命週期，當前相符**       | 零軸穿越（zero-crossing）分隔較早與當前生命週期。 | 過濾掉舊生命週期，保留當前的。成交（fill）跨越穿越點的委託（order）保有較早的成交（fill），只投影到委託（order）狀態，因此其已成交（fill）數量不被推斷。 |
| **多個生命週期，當前不符**       | 當前生命週期與 venue 部位（position）不同。     | 產生一筆合成部位（position）成交（fill），並為重放去重保留回報的委託（order），將其較早的成交（fill）投影到委託（order）狀態。 |
| **空倉（flat）部位（position）**        | 無論成交（fill）歷史為何，venue 回報空倉（flat）。     | 不調整。                                         |
| **無成交（fill）**               | 回報集不含成交（fill）。                         | 回傳空成交（fill）集。                           |

### 有界歷史情境

| 部位（position）回報 | 歷史回報                                        | 系統行為                                                       |
| -------------------- | ----------------------------------------------- | --------------------------------------------------------------- |
| **明確開倉**         | 完整、不完整或模糊的有界歷史。                  | 套用可用回報，並嘗試恢復到回報的數量與進場平均。未解決的差異阻擋啟動。 |
| **明確空倉（flat）**        | 完整、不完整或模糊的有界歷史。                  | 套用可用回報，並在產生啟用時關閉殘餘曝險（exposure）。未解決的數量差異阻擋啟動。 |
| **缺少**             | 有界歷史，有或無快取前身（predecessor）。       | 只恢復委託（order）狀態。成交（fill）不改變部位（position）或投資組合（portfolio）經濟數字。 |
| **被過濾**           | 部位（position）回報或金融商品（instrument）過濾器排除該回報。 | 部位（position）回報過濾讓有界成交（fill）僅及委託（order）。金融商品（instrument）過濾同時排除委託（order）與部位（position）。 |

## 常見對帳（reconciliation）問題

:::tip
面對持續問題時，在丟棄狀態或出清帳戶之前，先檢視 venue 回報與快取的所有權（ownership）。
:::

### 缺少交易回報

部分 venue 會過濾較舊的交易。調大 `reconciliation_lookback_mins` 或將所有事件本地持久化。明確有界的 adapter 會將歷史標記為不完整，使不受支援的成交（fill）不會改變部位（position）或投資組合（portfolio）經濟數字。

### 部位（position）不符

早於回看窗口的外部委託（external order）會造成部位（position）漂移（drift）。加大窗口、還原保留狀態，或讓權威部位（position）回報對帳（reconciliation）當前數量。只有作為深思熟慮的營運恢復步驟時，才將帳戶出清。

### NETTING 所有權（ownership）分裂

多個 strategy 可為同一帳戶與金融商品（instrument）持有快取部位（position），但 venue 回報的是單一帳戶層級淨部位（position）。恢復外部狀態時，建議每個 NETTING 帳戶／金融商品（instrument）配對只用一個認領 strategy。

### 重複的委託（order）ID

對帳（reconciliation）會對它們去重並記錄警告。頻繁重複可能代表 venue 資料完整性（data integrity）問題。

### 無法解析的金融商品（instrument）

回報引用了 adapter 從未載入的金融商品（instrument）。將它加入 `load_ids` 或設定 `load_all=True`。位於明確 `load_ids` 範圍外的回報屬設計上丟棄，無需處理。

### 精度差異

對帳（reconciliation）容差（tolerance）吸收微小的數量與進場價格差異。巨大差異可能代表缺少委託（order）。

### 亂序回報

早於委託（order）狀態回報送達的成交（fill）回報，會被延後直到委託（order）狀態可用。

## 對帳（reconciliation）不變量（invariant）

對帳（reconciliation）路徑對其處理的回報與部位（position），保留這些不變量（invariant）：

1. **委託（order）狀態**：即使歷史成交（fill）只套用到委託（order）狀態，權威回報仍能恢復精確的委託（order）狀態與已成交（fill）數量。
1. **明確部位（position）回報**：明確的開倉或空倉（flat）回報是數量目標。引擎會對齊它——在已配置時產生委託（order）與成交（fill）——或讓它保持未解決。缺少回報不是空倉（flat）。
1. **缺少部位（position）回報**：沒有範圍內部位（position）回報的明確有界歷史成交（fill），只更新委託（order）狀態，不改變部位（position）或投資組合（portfolio）經濟數字。
1. **部位（position）數量**：對帳（reconciliation）後的部位（position），在適用的數量容差（tolerance）內與權威 venue 回報相符。
1. **進場價格**：回報的進場平均，在啟動繼續之前於容差（tolerance）內匹配——回報標記 `OPENING_ONLY` 的平均除外。合成成交（fill）使用回報或計算的價格，且不會重構缺少的歷史損益（PnL）。
1. **ID 確定性**：合成 `trade_id` 與 `venue_order_id` 是邏輯事件的確定性函數，因此重放會跨重啟對它們去重。

## 相關指南

- [即時交易（live trading）](../../../../docs/concepts/live.md)：節點生命週期、配置、指標與關閉。
- [配置即時交易（live trading）節點](../../../../docs/how_to/configure_live_trading.md)：節點與引擎配置。
- [Adapters](../../../../docs/concepts/adapters.md)：venue 連線。
- [Execution](../../../../docs/concepts/execution/index.md)：命令結果與執行流程。
- [執行政策（Execution policies）](../../../../docs/concepts/execution/policies.md)：命令證據、持久化與恢復邊界。

## 譯註

- 原文站內絕對路徑連結（`/docs/python-api-latest/config.html#...LiveExecutionEngineConfig`）在譯文中改寫為完整 `https://nautilustrader.io/docs/...` URL（站內相對前綴在譯文位置無法解析，連結目標相同）；本版 EN 將該 API 名由 `LiveExecEngineConfig` 改為 `LiveExecutionEngineConfig`，譯文同步。
- 原文同頁錨點（`#bounded-history-safety`、`#order-only-fill-projection`、`#submission-recovery` 等）在譯文中改連原文檔案的對應錨點——譯文標題已中文化，中文錨點不穩定。
- 原文列舉之 adapter／venue（Hyperliquid、Binance Futures、Derive、Betfair `matchedDate`、Interactive Brokers TWS、Polymarket）與所有 config 鍵、事件名、欄位名逐字保留。
- 標題更動：EN「Fill adjustment without an explicit report bound」改名並反轉語義（已宣告 `lookback_start` 不再跳過調整），譯文標題由「無明確回報下界的成交（fill）調整」改為「成交（fill）調整」，情境表同理；EN「Reconciliation procedure」改名「Startup reconciliation」，譯文沿用 W0 既有標題「對帳（reconciliation）程序」；EN「In-flight order timeout resolution」重構為「In-flight checks」，譯文標題改為「在途（in-flight）檢查」。
- 新詞處理（glossary 已於本波補錄，見 B/C 表——allowance 為 C 類自然化，其餘五詞為 B 類）：execution-client origin 譯「執行客戶端來源（execution-client origin）」、companion trades 譯「伴隨交易（companion trades）」、bundled fills 譯「綁送成交（fill）」、hosted runs 譯「託管執行（hosted runs）」、allowance 譯「寬限（allowance）」、inventory 譯「庫存（inventory）」（與 accounting 頁暫譯一致）。
- 所有權（ownership）在 glossary 登錄為 Rust 語境；本頁用於 NETTING 委託（order）／部位（position）歸屬語境，仍每次括注以通過機械 gate。
- 本頁無 Python import 語境，無 v1 `nautilus_trader.(model|common).` 深 import 殘留。
- 本頁由 W0 結構遷移自查 concepts/reconciliation.md 遷入，併入原 concepts/execution.md 的「對帳（reconciliation）回報」節族；W2a 完成 EN `55c0e82053` 的內容重對齊（明確部位（position）回報權威性、提交恢復、來源（origin）繫結（binding）、進場均價驗證等新節全數譯入，頁內 W2a 待辦註解全數移除）。
