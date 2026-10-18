# OrderInitialized（委託初始化事件）

> 原文：[docs/concepts/events/order_initialized.md](../../../../docs/concepts/events/order_initialized.md) · 最後對齊 `55c0e82053`
> EN blob: `a41ea593ae397c863bf8f9e5e8a8b154a6579b72`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的種子事件頁——委託（order）生命週期的起點：新委託（order）在進入風控與提交之前，先由本事件完整描述其屬性並存入快取。本地新單與對帳（reconciliation）期間重建的外部委託（external order）都由它播種。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Orders](../../../../docs/concepts/orders/)（委託（order）狀態機）互補。

## 正文

`OrderInitialized` 是新委託（order）的種子事件。它攜帶足以把委託（order）送上 wire 傳輸、並以相同屬性重建它的資訊。執行管線會將委託（order）存入 `Cache`，並在 `MessageBus` 上發布此事件。

此事件同時做為本地建立的委託（order）與對帳（reconciliation）期間物化（materialize）的外部委託（external order）的種子。處理器（handler）：`on_order_initialized`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderInitialized` 還攜帶：

| 欄位                    | Python 型別                     | 必填/預設 | 說明                                            |
| ----------------------- | ------------------------------- | --------- | ---------------------------------------------- |
| `order_side`            | `OrderSide`                     | 必填      | 委託（order）邊。                              |
| `order_type`            | `OrderType`                     | 必填      | 委託（order）類型。                            |
| `quantity`              | `Quantity`                      | 必填      | 委託（order）數量。                            |
| `time_in_force`         | `TimeInForce`                   | 必填      | 委託（order）的有效時間（time-in-force）。     |
| `post_only`             | `bool`                          | 必填      | 委託（order）是否只提供流動性。                |
| `reduce_only`           | `bool`                          | 必填      | 委託（order）是否帶有 reduce-only 指示。       |
| `quote_quantity`        | `bool`                          | 必填      | 數量是否以報價貨幣計價。                       |
| `reconciliation`        | `bool`                          | 必填      | 此事件是否於對帳（reconciliation）期間產生。   |
| `price`                 | `Price` 或 `None`               | `None`    | 限價。                                         |
| `activation_price`      | `Price` 或 `None`               | `None`    | 追蹤停損單（trailing-stop order）的啟動價格（activation price）。  |
| `trigger_price`         | `Price` 或 `None`               | `None`    | 停損觸發價。                                   |
| `trigger_type`          | `TriggerType` 或 `None`         | `None`    | 觸發類型。                                     |
| `limit_offset`          | `Decimal` 或 `None`             | `None`    | 限價的追蹤偏移（trailing offset）。                               |
| `trailing_offset`       | `Decimal` 或 `None`             | `None`    | 觸發價的追蹤偏移（trailing offset）。                             |
| `trailing_offset_type`  | `TrailingOffsetType` 或 `None`  | `None`    | 追蹤偏移（trailing offset）類型。                                 |
| `expire_time`           | `int` 或 `None`                 | `None`    | UNIX 到期時間戳（奈秒）。                      |
| `display_qty`           | `Quantity` 或 `None`            | `None`    | 顯示在公開 book 上的數量。                     |
| `emulation_trigger`     | `TriggerType` 或 `None`         | `None`    | 本地 emulation 的市場價格觸發。                |
| `trigger_instrument_id` | `InstrumentId` 或 `None`        | `None`    | 提供 emulation 觸發的金融商品（instrument）。  |
| `contingency_type`      | `ContingencyType` 或 `None`     | `None`    | 委託（order）的連動類型。                      |
| `order_list_id`         | `OrderListId` 或 `None`         | `None`    | 關聯的委託（order）清單（order list）ID。               |
| `linked_order_ids`      | `list[ClientOrderId]` 或 `None` | `None`    | 連結的客戶端委託（order） ID（client order ID）。       |
| `parent_order_id`       | `ClientOrderId` 或 `None`       | `None`    | 父委託（order）的客戶端委託（order） ID（client order ID）。 |
| `exec_algorithm_id`     | `ExecAlgorithmId` 或 `None`     | `None`    | 執行演算法（execution algorithm）ID。          |
| `exec_algorithm_params` | `dict[str, str]` 或 `None`      | `None`    | 執行演算法（execution algorithm）參數。        |
| `exec_spawn_id`         | `ClientOrderId` 或 `None`       | `None`    | 衍生出此單的主委託（primary order）客戶端委託（order） ID（client order ID）。 |
| `tags`                  | `list[str]` 或 `None`           | `None`    | 使用者自訂標籤。                               |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_initialized(self, event: OrderInitialized) -> None:
    self.log.info(
        f"Initialized {event.order_type} {event.order_side} {event.quantity} {event.instrument_id}",
    )
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）類型與狀態機。

## 譯註

- 「種子事件」為 seed event 的自然化譯法：一張委託（order）的所有屬性都由本事件一次性給定，後續事件只改變狀態或成交（fill）歷史。
- emulated 委託（order）在釋出（release）轉換為 `MARKET`／`LIMIT` 時，會另經一個新的 `OrderInitialized` 種子事件重建（見已譯的 emulated 委託（order）頁）；`exec_spawn_id` 則指向執行演算法（execution algorithm）語境下衍生出此單的主委託（primary order）。
