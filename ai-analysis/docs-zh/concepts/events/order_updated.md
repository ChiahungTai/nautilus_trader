# OrderUpdated（委託更新事件）

> 原文：[docs/concepts/events/order_updated.md](../../../../docs/concepts/events/order_updated.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的修改成功事件頁——`PENDING_UPDATE` 之後的好結局：委託（order）的數量、價格或觸發價已被修改，狀態回到先前的活躍狀態（例如 `ACCEPTED`）。與 `OrderModifyRejected`（修改被駁回（rejected））成對；修改來源可以是 venue（交易場所）、模擬撮合引擎（matching engine）、本地 order emulator 或對帳（reconciliation）。

## 正文

`OrderUpdated` 記錄委託（order）的數量、價格或觸發價的變更。執行管線將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。變更可來自交易場所、模擬撮合引擎（matching engine）、本地 order emulator 或對帳（reconciliation）。

典型轉移：`PENDING_UPDATE` -> 先前狀態（例如 `ACCEPTED`）。處理器（handler）：`on_order_updated`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderUpdated` 還攜帶：

| 欄位               | Python 型別              | 必填/預設        | 說明                                        |
| ------------------ | ------------------------ | ---------------- | -------------------------------------------- |
| `venue_order_id`   | `VenueOrderId` 或 `None` | `None`           | venue 指派的委託（order）識別碼（若已知）。  |
| `account_id`       | `AccountId` 或 `None`    | `None`           | 與該委託（order）關聯的帳戶（若已知）。      |
| `quantity`         | `Quantity`               | 必填             | 委託（order）的當前數量。                    |
| `price`            | `Price` 或 `None`        | `None`           | 委託（order）的當前價格。                    |
| `trigger_price`    | `Price` 或 `None`        | `None`           | 委託（order）的當前觸發價。                  |
| `is_quote_quantity`| `bool`                   | `False`          | 委託（order）數量是否以計價貨幣（quote currency）計。 |
| `reconciliation`   | `bool`                   | 必填             | 是否於對帳（reconciliation）期間產生。       |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_updated(self, event: OrderUpdated) -> None:
    self.log.info(
        f"Order {event.client_order_id} updated: qty={event.quantity} price={event.price}",
    )
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派發與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）型別與狀態機。

## 譯註

- 「計價貨幣（quote currency）」為本頁起用的譯法，未登錄 glossary（建議見翻譯報告）。`is_quote_quantity` 常見於 crypto venue（如 BINANCE 的 quote-quantity 市價單語意）。
