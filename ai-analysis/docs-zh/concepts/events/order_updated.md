# OrderUpdated（委託更新事件）

> 原文：[docs/concepts/events/order_updated.md](../../../../docs/concepts/events/order_updated.md) · 最後對齊 `55c0e82053`
> EN blob: `0859381c67203ccbcde5522942c01de835882acf`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的修改成功事件頁——`PENDING_UPDATE` 之後的好結局：委託（order）的數量、價格、觸發價或計算保護價（protection price）已被修改，狀態回到先前的活躍狀態（例如 `ACCEPTED`）。與 `OrderModifyRejected`（修改被駁回（rejected））成對；修改來源可以是 venue（交易場所）、模擬撮合引擎（matching engine）、本地 order emulator 或對帳（reconciliation）。

## 正文

`OrderUpdated` 記錄委託（order）的數量、價格、觸發價或計算保護價（protection price）的變更。執行管線將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。變更可來自交易場所、模擬撮合引擎（matching engine）、本地 order emulator 或對帳（reconciliation）。

典型轉移：`PENDING_UPDATE` -> 先前狀態（例如 `ACCEPTED`）。處理器（handler）：`on_order_updated`。

## 契約

`quantity` 是委託（order）的**毛額（gross）**數量：包含已成交（fill）的數量與任何非重開（reopen）的作廢（void）數量（見 [OrderFillVoided](../../../../docs/concepts/events/order_fill_voided.md)）。Nautilus 將運作中的剩餘量（leaves）推導為

```text
leaves_qty = max(quantity - filled_qty - non_reopened_voided_qty, 0)
```

因此非重開（reopen）的作廢（void）在之後的更新中持續被排除在剩餘量（leaves）之外，adapter 無需自行將它從 `quantity` 淨額化。以淨額申報 `quantity`（已扣除非重開（reopen）作廢（void）量）的 adapter，會使該數量在剩餘量（leaves）中被扣減兩次。

**終態對帳（reconciliation）**是例外。一筆對帳（reconciliation）更新（`reconciliation=True`）若其 `quantity` 等於委託（order）非零的 `filled_qty`，會將委託（order）以 `FILLED` 結案。此處的 `quantity` 是有效的成交（fill）數量，為扣除作廢（void）數量後的淨值。因此，以實際成交（fill）量為委託（order）結案的 adapter，申報的是 `filled_qty` 而非毛額（gross）數量。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderUpdated` 還攜帶：

| 欄位                | Python 型別              | 必填/預設        | 說明                                                  |
| ------------------- | ------------------------ | ---------------- | ----------------------------------------------------- |
| `venue_order_id`    | `VenueOrderId` 或 `None` | `None`           | venue 指派的委託（order）識別碼（若已知）。           |
| `account_id`        | `AccountId` 或 `None`    | `None`           | 與該委託（order）關聯的帳戶（若已知）。               |
| `quantity`          | `Quantity`               | 必填             | 委託（order）的當前數量。                             |
| `price`             | `Price` 或 `None`        | `None`           | 委託（order）的當前價格。                             |
| `trigger_price`     | `Price` 或 `None`        | `None`           | 委託（order）的當前觸發價。                           |
| `protection_price`  | `Price` 或 `None`        | `None`           | 委託（order）的計算保護價（protection price）。       |
| `is_quote_quantity` | `bool`                   | `False`          | 委託（order）數量是否以計價貨幣（quote currency）計。 |
| `reconciliation`    | `bool`                   | 必填             | 是否於對帳（reconciliation）期間產生。                |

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

- 「計價貨幣（quote currency）」已登錄 glossary B 表（base / quote / cost currency 詞對家族）。`is_quote_quantity` 常見於 crypto venue（如 BINANCE 的 quote-quantity 市價單語意）。
- 「計算保護價（protection price）」為本頁起用的譯法（`protection_price` 欄位語境），已登錄 glossary B 表——protection price 詞對「保護價（protection price）」，派生形逐次括注。
- 「契約」節與 [OrderFillVoided](../../../../docs/concepts/events/order_fill_voided.md) 頁「adapter 需求」第 4 條互相印證（毛額（gross）申報規則同源）；「毛額（gross）」為 glossary B 表詞對、「剩餘量（leaves）」為 C 表自然化詞對（working／leaves 家族）。
