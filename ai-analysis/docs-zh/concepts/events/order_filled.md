# OrderFilled（委託成交事件）

> 原文：[docs/concepts/events/order_filled.md](../../../../docs/concepts/events/order_filled.md) · 最後對齊 `55c0e82053`
> EN blob: `b59c21ca0b9133f92e6ed5a8294fba6665b23b1c`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的成交（fill）事件頁——委託（order）生命週期中最核心的事件。`OrderFilled` 定義在 model crate（`crates/model`），由 `ExecutionEngine` 套用到委託（order）上，是驅動部位（position）生命週期事件（開倉／加減倉／平倉）的引擎。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共同欄位）、[Positions](../../../../docs/concepts/positions.md)（部位（position）如何由成交（fill）聚合而成）互補。

## 正文

`OrderFilled` 記錄一筆對委託（order）的部分或全部執行。`ExecutionEngine` 將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。來自 live 執行、對帳（reconciliation）與模擬撮合的成交（fill）共同驅動部位（position）生命週期事件。

典型轉移：`ACCEPTED` -> `FILLED` / `PARTIALLY_FILLED`。處理器（handler）：`on_order_filled`。

一筆成交（fill）帶著委託（order）上既有的 `trade_id`、但以新的 `last_px` 送達時，是**價格重述（price restatement）**。它重述該交易的會計價格，不套用任何數量、狀態變更或投資組合（portfolio）經濟數字。

跨成交（fill）事件累加 `last_qty` 的處理器（handler）必須跳過重述（restatement）。偵測方式：檢查 `order.events`，找出帶有相同 `trade_id` 但不同 `event_id` 的較早 `OrderFilled`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderFilled` 還攜帶：

| 欄位            | Python 型別                | 必填/預設        | 說明                                                                    |
| --------------- | -------------------------- | ---------------- | ----------------------------------------------------------------------- |
| `venue_order_id` | `VenueOrderId`             | 必填             | venue（交易場所）指派的委託（order）識別碼。                                |
| `account_id`     | `AccountId`                | 必填             | 與此成交（fill）關聯的帳戶。                                                |
| `trade_id`       | `TradeId`                  | 必填             | venue 指派的撮合交易 ID。                                                  |
| `position_id`    | `PositionId` 或 `None`     | `None`           | 與此成交（fill）關聯的部位（position）ID。                                          |
| `order_side`     | `OrderSide`                | 必填             | 執行方向的委託（order）邊。                                                        |
| `order_type`     | `OrderType`                | 必填             | 執行的委託（order）類型。                                                          |
| `last_qty`       | `Quantity`                 | 必填             | 此筆執行的成交（fill）數量。                                                      |
| `last_px`        | `Price`                    | 必填             | 此筆執行的成交（fill）價，**不是**平均價。                                           |
| `currency`       | `Currency`                 | 必填             | 成交（fill）價的貨幣。                                                            |
| `commission`     | `Money` 或 `None`          | `None`           | 此筆成交（fill）的手續費（若有申報）。                                              |
| `liquidity_side` | `LiquiditySide`            | 必填             | 執行的流動性方向（liquidity side）（`MAKER`、`TAKER` 或 `NO_LIQUIDITY_SIDE`）。 |
| `info`           | `dict[str, str]` 或 `None` | `None`           | 額外的 venue 或 adapter 專屬成交（fill）詮釋資料（metadata）。                                   |
| `reconciliation` | `bool`                     | 必填             | 此事件是否於 對帳（reconciliation）期間產生。                                 |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_filled(self, event: OrderFilled) -> None:
    self.log.info(
        f"Filled {event.last_qty} @ {event.last_px} "
        f"({event.liquidity_side}) commission={event.commission}",
    )
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Positions](../../../../docs/concepts/positions.md) — 由成交（fill）建立與修改的部位（position）。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）類型與狀態機。

## 譯註

- `last_px` 的語意陷阱（原文明示）：它是**此筆執行**的價格，不是 `Order.avg_px` 那種平均價——v2 中 `avg_px` 已改為 `Decimal`（見 `MIGRATION_V2.md`），兩者不可混用。
- 「重述（restatement）／價格重述（price restatement）」見 glossary C 表（execution 語境）；已譯的 [Execution](../../../../docs/concepts/execution/index.md) 頁與 [Execution Policies](../../../../docs/concepts/execution/policies.md) 頁同詞——重述只改會計價格、不動撮合數量，與 `OrderFillVoided`（更正數量，而非價格）分工互補。
- 本頁引用的「共通欄位」定義在 [Events 索引](../../../../docs/concepts/events/index.md)——events 群的入口頁（ZH 譯本已上線）。
