# PositionClosed（部位平倉事件）

> 原文：[docs/concepts/events/position_closed.md](../../../../docs/concepts/events/position_closed.md) · 最後對齊 `55c0e82053`
> EN blob: `f37531caf203e7a261c328a486c0dba0396afdd6`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的部位（position）平倉頁——部位（position）生命週期的終點快照：一筆成交（fill）使數量歸零（出清），或成交（fill）修正（fill correction）後部位（position）維持關閉，`ExecutionEngine` 發出此事件並附上最終成績單（已實現報酬、已實現損益（PnL）、持有期間）。

## 正文

`PositionClosed` 記錄部位（position）的最終快照。`ExecutionEngine` 在一筆成交（fill）出清部位（position），或成交（fill）修正（fill correction）後被修正的部位（position）維持關閉時，發出此事件。見[從成交（fill）到部位（position）](../../../../docs/concepts/events/index.md#from-fill-to-position-the-causal-chain)。處理器（handler）：`on_position_closed`。

## 欄位

完整欄位矩陣見[部位（position）事件欄位](../../../../docs/concepts/events/index.md#position-event-fields)。描述平倉與最終結果的欄位有：

| 欄位               | Python 型別               | 說明                                             |
| ------------------ | ------------------------- | ------------------------------------------------- |
| `closing_order_id` | `ClientOrderId` 或 `None` | 平掉該部位（position）的客戶端委託（order） ID（client order ID）（若有）。 |
| `peak_quantity`    | `Quantity`                | 該部位（position）達到過的最大方向性數量。        |
| `peak_qty`         | `Quantity`                | `peak_quantity` 的相容別名。                      |
| `avg_px_close`     | `float` 或 `None`         | 平均出場價（若有）。                              |
| `realized_return`  | `float`                   | 該部位（position）的最終已實現報酬。              |
| `realized_pnl`     | `Money` 或 `None`         | 最終已實現損益（PnL）（若有）。                   |
| `unrealized_pnl`   | `Money`                   | 由引擎設為零。                                    |
| `duration`         | `int`                     | 總開倉持有期間（奈秒）。                          |
| `ts_opened`        | `int`                     | 部位（position）開倉時的 UNIX 時間戳（奈秒）。    |
| `ts_closed`        | `int` 或 `None`           | 部位（position）平倉時的 UNIX 時間戳（奈秒）。    |

平倉時 `side` 為 `FLAT`，且 `unrealized_pnl` 為零。

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_position_closed(self, event: PositionClosed) -> None:
    self.log.info(
        f"Closed {event.instrument_id}: realized={event.realized_pnl} "
        f"return={event.realized_return}",
    )
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派發與成交（fill）到部位（position）的因果鏈。
- [Positions](../../../../docs/concepts/positions.md) — 部位（position）生命週期、聚合與損益（PnL）。
- [Orders](../../../../docs/concepts/orders/) — 其成交（fill）開倉與平倉部位（position）的委託（order）。

## 譯註

- 翻轉情境（一筆成交（fill）同時平舊倉、開新倉）會成對發出 `PositionClosed` 與 `PositionOpened`——`closing_order_id` 指向的是平掉舊部位（position）的那張委託（order），因果鏈細節見 events 索引。
