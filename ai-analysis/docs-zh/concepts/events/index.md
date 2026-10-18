# 事件（Events）

> 原文：[docs/concepts/events/index.md](../../../../docs/concepts/events/index.md) · 最後對齊 `55c0e82053` · EN blob: `9d1f866157e608b32020556a4f697e583166197d`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的入口頁：NautilusTrader 把執行、部位（position）、帳戶與時間變化全部建模為事件，由 `MessageBus` 路由派發。本頁給出四類事件總覽、處理器（handler）派發順序（特定處理器（handler）先於彙總處理器（handler），且僅在 strategy 運行期間派發；Python data actor 不接收委託（order）事件）、委託（order）事件轉移總表與**共通的 Python 委託（order）事件欄位**（本群其餘各頁的欄位表都以此為基底）、部位（position）事件從成交（fill）到部位（position）的因果鏈（mermaid 序列圖＋逐步分解）、三個部位（position）事件類別的完整欄位矩陣，以及帳戶事件的收尾。

## 正文

NautilusTrader 將執行、部位（position）、帳戶與時間變化建模為事件。`MessageBus` 把這些事件路由給感興趣的元件，並在支援的場合路由給 strategy 的處理器（handler）。本指南涵蓋事件型別、其派發方式，以及委託（order）成交（fill）與修正如何產生部位（position）事件。

## 事件分類

| 分類             | 範例                                            | 來源                            |
| ---------------- | ----------------------------------------------- | ------------------------------- |
| 委託（order）    | `OrderAccepted`、`OrderFilled`、`OrderCanceled` | 執行管線                        |
| 部位（position） | `PositionOpened`、`PositionAdjusted`            | 成交（fill）與會計變動          |
| 帳戶             | `AccountState`                                  | `ExecutionClient` / `Portfolio` |
| 時間             | `TimeEvent`                                     | `Clock`（計時器與警示）         |

## 處理器（handler）派發

當事件抵達 strategy 時，系統以固定順序呼叫處理器（handler）。**特定處理器（handler）**先於**彙總處理器（handler）**執行，因此你可以在任一粒度處理事件，或兩者併用。

strategy **僅在運行期間**把事件傳遞給它的處理器（handler）。在啟動之前或停止之後抵達的事件不會被派發。

Python data actor 不公開委託（order）事件回呼（callback）或原始訊息匯流排（message bus）。請使用訊號（signal）把衍生值從 strategy 傳送給 data actor。見 [Actors：委託（order）事件處理](../../../../docs/concepts/actors.md#order-event-handling)。

### 委託（order）事件

1. 特定處理器（handler）（例如 `on_order_filled`）。
1. `on_order_event`（接收所有委託（order）事件）。

### 部位（position）事件

對於派發給 strategy 的部位（position）生命週期事件：

1. 特定處理器（handler）（例如 `on_position_opened`）。
1. `on_position_event`（接收所有被派發的部位（position）生命週期事件）。

### 時間事件

計時器與警示產生 `TimeEvent` 物件。呼叫 `set_timer` 或 `set_time_alert` 時傳入 `callback`，可把事件導向你自己的方法。

若省略回呼（callback）：

- 若存在以同名註冊過的回呼（callback），則使用它。
- 否則事件會遞送給 `on_time_event`。

## 委託（order）事件

委託（order）事件會初始化委託（order）、改變其狀態，或修正其成交（fill）歷史。執行管線把它們套用到委託（order）與快取（cache），然後發布到 `MessageBus` 上。下表列出主要轉移。部分成交（fill）、外部與已觸發的委託（order）還支援額外轉移，詳見完整的[委託（order）狀態流](../../../../docs/concepts/orders/index.md#order-state-flow)。

| 事件                                                                              | 主要轉移                                           | 處理器（handler）          |
| ---------------------------------------------------------------------------------- | -------------------------------------------------- | -------------------------- |
| [`OrderInitialized`](../../../../docs/concepts/events/order_initialized.md)        | 建立或物化（materialize）委託（order）             | `on_order_initialized`     |
| [`OrderDenied`](../../../../docs/concepts/events/order_denied.md)                  | Initialized -> Denied                              | `on_order_denied`          |
| [`OrderEmulated`](../../../../docs/concepts/events/order_emulated.md)              | Initialized -> Emulated                            | `on_order_emulated`        |
| [`OrderReleased`](../../../../docs/concepts/events/order_released.md)              | Emulated -> Released                               | `on_order_released`        |
| [`OrderSubmitted`](../../../../docs/concepts/events/order_submitted.md)            | Initialized/Released -> Submitted                  | `on_order_submitted`       |
| [`OrderAccepted`](../../../../docs/concepts/events/order_accepted.md)              | Submitted -> Accepted                              | `on_order_accepted`        |
| [`OrderRejected`](../../../../docs/concepts/events/order_rejected.md)              | Submitted -> Rejected                              | `on_order_rejected`        |
| [`OrderTriggered`](../../../../docs/concepts/events/order_triggered.md)            | Accepted -> Triggered                              | `on_order_triggered`       |
| [`OrderPendingUpdate`](../../../../docs/concepts/events/order_pending_update.md)   | Accepted -> PendingUpdate                          | `on_order_pending_update`  |
| [`OrderPendingCancel`](../../../../docs/concepts/events/order_pending_cancel.md)   | Accepted -> PendingCancel                          | `on_order_pending_cancel`  |
| [`OrderUpdated`](../../../../docs/concepts/events/order_updated.md)                | PendingUpdate -> 先前狀態                          | `on_order_updated`         |
| [`OrderModifyRejected`](../../../../docs/concepts/events/order_modify_rejected.md) | PendingUpdate -> 先前狀態                          | `on_order_modify_rejected` |
| [`OrderCancelRejected`](../../../../docs/concepts/events/order_cancel_rejected.md) | PendingCancel -> 先前狀態                          | `on_order_cancel_rejected` |
| [`OrderCanceled`](../../../../docs/concepts/events/order_canceled.md)              | PendingCancel/Accepted -> Canceled                 | `on_order_canceled`        |
| [`OrderExpired`](../../../../docs/concepts/events/order_expired.md)                | Accepted -> Expired                                | `on_order_expired`         |
| [`OrderFilled`](../../../../docs/concepts/events/order_filled.md)                  | Accepted -> Filled/PartiallyFilled                 | `on_order_filled`          |
| [`OrderFillVoided`](../../../../docs/concepts/events/order_fill_voided.md)         | 修正已知成交（fill），或對未知成交（fill）斷言終態 | `on_order_fill_voided`     |

### 共通的 Python 委託（order）事件欄位

每個具體的 Python 委託（order）事件都公開這些欄位：

| 欄位              | 說明                                      |
| ----------------- | ----------------------------------------- |
| `trader_id`       | Trader 實例識別碼。                       |
| `strategy_id`     | 與該委託（order）關聯的 strategy。        |
| `instrument_id`   | 該委託（order）的金融商品（instrument）。 |
| `client_order_id` | 客戶端指派的委託（order）識別碼。         |
| `event_id`        | 唯一的事件識別碼。                        |
| `ts_event`        | 事件發生時的 UNIX 時間戳（奈秒）。        |
| `ts_init`         | 事件初始化時的 UNIX 時間戳（奈秒）。      |
| `causation_id`    | 導致此事件的來源事件或回報（若已知）。    |

每個委託（order）事件頁面會列出其型別專屬欄位。其中包括 `venue_order_id`、`account_id` 與 `reconciliation`——僅出現在有公開它們的 Python 事件類別上。例如 [`OrderFilled`](../../../../docs/concepts/events/order_filled.md) 額外加入 `last_qty`、`last_px`、`trade_id` 與 `commission`。[`OrderFillVoided`](../../../../docs/concepts/events/order_fill_voided.md) 標識被修正的交易，並攜帶其累計作廢（void）數量。

## 部位（position）事件

部位（position）生命週期事件描述由成交（fill）與成交（fill）修正（fill correction）造成的快取（cache）部位（position）變動。`ExecutionEngine` 處理每個 `OrderFilled`、更新或建立部位（position），並發出對應的生命週期事件。

當 `OrderFillVoided` 修正一筆已在本地套用的成交（fill）時，引擎會從該部位（position）的有效成交（fill）歷史重建每個受影響的快取（cache）部位（position）。它**不會**發出一筆反向成交（fill）。發布該修正後，引擎對維持開倉的被修正部位（position）發出 `PositionChanged`，對已關閉的發出 `PositionClosed`。僅涉及委託（order）的修正不會產生部位（position）事件。

| 事件                                                                      | 觸發時機                                           | 處理器（handler）     |
| ------------------------------------------------------------------------- | -------------------------------------------------- | --------------------- |
| [`PositionOpened`](../../../../docs/concepts/events/position_opened.md)   | 一筆成交（fill）建立新部位（position）。           | `on_position_opened`  |
| [`PositionChanged`](../../../../docs/concepts/events/position_changed.md) | 成交（fill）或修正改變了開倉中的部位（position）。 | `on_position_changed` |
| [`PositionClosed`](../../../../docs/concepts/events/position_closed.md)   | 成交（fill）或修正使數量歸零。                     | `on_position_closed`  |

:::warning[PositionAdjusted 永遠不會送達部位（position）處理器（handler）]
[`PositionAdjusted`](../../../../docs/concepts/positions.md#position-adjustments) 記錄正常成交（fill）之外的數量或已實現損益（PnL）變動，例如基準貨幣（base / quote / cost currency）手續費與資金費用（funding）。`ExecutionEngine` 會發布它，但 `on_position_event` 與任何特定處理器（handler）都不會收到它。請檢查 `position.adjustments()` 取得記錄的歷史。
:::

### 從成交（fill）到部位（position）：因果鏈

下圖顯示單一個 `OrderFilled` 事件如何產生部位（position）事件——此即委託（order）管理與部位（position）追蹤之間的環節。

```mermaid
sequenceDiagram
    participant Venue as Venue
    participant EE as ExecutionEngine
    participant Cache as Cache
    participant Strategy as Strategy

    Venue-->>EE: OrderFilled
    EE->>EE: apply fill to order
    EE->>Cache: update order state
    EE->>EE: determine position ID

    alt No existing position
        EE->>Cache: add new Position
        EE->>Strategy: PositionOpened
    else Position open, not closed by fill
        EE->>Cache: update Position
        EE->>Strategy: PositionChanged
    else Fill closes the position
        EE->>Cache: update Position
        EE->>Strategy: PositionClosed
    end
```

逐步分解：

1. **成交（fill）抵達**：`ExecutionEngine` 透過執行管線收到一個 `OrderFilled` 事件。
1. **委託（order）狀態**：引擎把該成交（fill）套用到委託（order）物件，並將更新後的
   委託（order）寫入 `Cache`。
1. **部位（position）ID**：引擎依 OMS 型別與 strategy 配置，判定這筆成交（fill）
   歸屬哪個部位（position）。
1. **部位（position）生命週期**：引擎以下列三種方式之一建立或更新部位（position）：
   - 此 ID **不存在部位（position）**：引擎從該成交（fill）建立一個 `Position`、
     加入 `Cache`，並發出 `PositionOpened`。
   - **部位（position）存在且成交（fill）後維持開倉**：引擎把該成交（fill）套用到
     部位（position）、更新 `Cache`，並發出 `PositionChanged`。
   - **部位（position）存在且被平倉**（數量歸零）：引擎套用該成交（fill）、更新
     `Cache`，並發出 `PositionClosed`。
1. **部位（position）翻轉**：當一筆成交（fill）使部位（position）翻轉（例如多頭 10
   部位（position）遭遇一筆 15 的賣出），引擎會把該成交（fill）拆成兩部分：一部分
   平掉原始部位（position）（`PositionClosed`），另一部分開出新部位（position）
   （`PositionOpened`）。

### 部位（position）事件欄位

三個部位（position）生命週期事件類別共享一組核心欄位，並隨部位（position）發展公開額外欄位。打勾代表該 Python 類別公開此欄位。橫線代表該類別沒有此欄位。

| 欄位               | Opened | Changed | Closed | 說明                                                                      |
| ------------------ | ------ | ------- | ------ | ------------------------------------------------------------------------- |
| `trader_id`        | ✓      | ✓       | ✓      | Trader 實例識別碼。                                                       |
| `strategy_id`      | ✓      | ✓       | ✓      | 擁有該部位（position）的 strategy。                                       |
| `instrument_id`    | ✓      | ✓       | ✓      | 該部位（position）的金融商品（instrument）。                              |
| `position_id`      | ✓      | ✓       | ✓      | 唯一的部位（position）識別碼。                                            |
| `account_id`       | ✓      | ✓       | ✓      | 該部位（position）所屬帳戶。                                              |
| `opening_order_id` | ✓      | ✓       | ✓      | 開立該部位（position）的委託（order）。                                   |
| `closing_order_id` | -      | -       | ✓      | 平掉該部位（position）的委託（order）。                                   |
| `entry`            | ✓      | ✓       | ✓      | 開倉成交（fill）的方向。                                                  |
| `side`             | ✓      | ✓       | ✓      | 當前部位（position）方向。                                                |
| `signed_qty`       | ✓      | ✓       | ✓      | 帶符號數量（負數＝空頭）。                                                |
| `quantity`         | ✓      | ✓       | ✓      | 不帶符號的部位（position）數量。                                          |
| `peak_quantity`    | -      | ✓       | ✓      | 持有過的最大數量。                                                        |
| `peak_qty`         | -      | ✓       | ✓      | `peak_quantity` 的相容別名。                                              |
| `last_qty`         | ✓      | ✓       | ✓      | 該成交（fill）或修正的數量。                                              |
| `last_px`          | ✓      | ✓       | ✓      | 該成交（fill）或修正的價格。                                              |
| `currency`         | ✓      | ✓       | ✓      | 部位（position）計價貨幣（base / quote / cost currency）。                |
| `avg_px_open`      | ✓      | ✓       | ✓      | 平均進場價。                                                              |
| `avg_px_close`     | -      | ✓       | ✓      | 平均出場價（若有）。                                                      |
| `realized_return`  | -      | ✓       | ✓      | 已實現報酬率（比率形式）。                                                |
| `realized_pnl`     | ✓      | ✓       | ✓      | 當前週期以成本貨幣（base / quote / cost currency）計的已實現損益（PnL）。 |
| `unrealized_pnl`   | -      | ✓       | ✓      | 由引擎設為零。                                                            |
| `duration`         | -      | -       | ✓      | 持有時間（奈秒）。                                                        |
| `ts_opened`        | -      | ✓       | ✓      | 部位（position）開倉時間戳。                                              |
| `ts_closed`        | -      | -       | ✓      | 部位（position）平倉時間戳。                                              |
| `event_id`         | ✓      | ✓       | ✓      | 唯一的事件識別碼。                                                        |
| `ts_event`         | ✓      | ✓       | ✓      | 觸發事件的時間戳。                                                        |
| `ts_init`          | ✓      | ✓       | ✓      | 事件建立時間戳。                                                          |

### 從委託（order）追溯部位（position）

`Cache` 提供在委託（order）與部位（position）之間導覽的方法：

```python
# From a position, find all orders that contributed fills
orders = self.cache.orders_for_position(position.id)

# From an order, find the position it belongs to
position = self.cache.position_for_order(order.client_order_id)

# The opening order is stored directly on the position
opening_order_id = position.opening_order_id
```

## 帳戶事件

`AccountState` 事件代表餘額與保證金的快照。它們在下列時機觸發：

- venue（交易場所）透過執行客戶端回報帳戶更新。
- `Portfolio` 在部位（position）更新後重算帳戶狀態（針對啟用
  `calculate_account_state` 的保證金帳戶）。

帳戶狀態包含餘額、保證金、帳戶類型與基準貨幣（base / quote / cost currency）。`Portfolio` 內部訂閱這些事件以維持
曝險（exposure）與餘額追蹤。完整欄位清單見 [`AccountState`](../../../../docs/concepts/events/account_state.md)。

## 相關指南

- [Orders](../../../../docs/concepts/orders/) — 委託（order）型別與狀態機。
- [Positions](../../../../docs/concepts/positions.md) — 部位（position）生命週期與損益（PnL）。
- [Execution](../../../../docs/concepts/execution/index.md) — 執行流程與風控檢查。
- [Strategies](../../../../docs/concepts/strategies.md) — strategy 中的處理器（handler）實作。
- [Architecture](../../../../docs/concepts/architecture.md) — 資料與執行流模式。

## 譯註

- 本頁是 events/ 群的入口，定義**共通的 Python 委託（order）事件欄位**與**部位（position）事件欄位矩陣**——本群其他頁面以錨點回連此處；依本 corpus 慣例，譯文錨點一律連原文（[共通欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)／[部位（position）事件欄位](../../../../docs/concepts/events/index.md#position-event-fields)／[因果鏈](../../../../docs/concepts/events/index.md#from-fill-to-position-the-causal-chain)）。
- 轉移表中的狀態名（`Initialized`、`PendingUpdate` 等）為 `OrderStatus` enum 值的省略拼法，依機械規則保留原文。
- 「彙總處理器（handler）」對應原文 aggregate handler（`on_order_event`／`on_position_event`）；「部位（position）翻轉（position flip）」對應 glossary 既有譯名翻轉情境（flip case）——本頁步驟標籤隨上游從「Flip case」改為「Position flip」。貨幣三詞（基準貨幣（base currency）／計價貨幣（quote currency）／成本貨幣（cost currency））與峰值數量（peak quantity）、成交修正（fill correction）均已登錄 glossary。
- 上游（55c0e82053）將原「Event handling」節併入「Handler dispatch」：data actor 段落移入該節；`on_order_filled()`／`on_order_event()` 總覽句與「Override `on_order_event`」tip 為上游直接刪除（未移往他頁，已驗證），譯文隨之調整。
- `callback` 在 time events 段以 code 格式出現（`callback` 參數名）時保留原文；其餘 prose 語境譯「回呼（callback）」。
- 本頁無 Python import 範例，無 v1 殘留需註記。
