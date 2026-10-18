# PositionChanged（部位變更事件）

> 原文：[docs/concepts/events/position_changed.md](../../../../docs/concepts/events/position_changed.md) · 最後對齊 `55c0e82053`
> EN blob: `0901a2c15106c08ce86d6de3baf10ef48e1f1746`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的部位（position）變更頁——開倉之後、平倉之前的每一步：成交（fill）改變開倉中的部位（position）而未使其歸零，或成交（fill）修正（fill correction）後部位（position）仍開倉，都發出此事件。加倉、減倉與翻轉的中間狀態都在這裡浮現（峰值數量（peak quantity）、平均出場價、已實現損益（PnL）逐步累積）。

## 正文

`PositionChanged` 記錄一次使部位（position）維持開倉的更新。`ExecutionEngine` 在成交（fill）改變開倉中的部位（position）而未將其平倉時，或在成交（fill）修正（fill correction）後被修正的部位（position）仍開倉時，發出此事件。見[從成交（fill）到部位（position）](../../../../docs/concepts/events/index.md#from-fill-to-position-the-causal-chain)。處理器（handler）：`on_position_changed`。

## 欄位

完整欄位矩陣見[部位（position）事件欄位](../../../../docs/concepts/events/index.md#position-event-fields)。除開倉快照欄位之外，`PositionChanged` 還公開：

| 欄位              | Python 型別       | 說明                                                   |
| ----------------- | ----------------- | ------------------------------------------------------- |
| `peak_quantity`   | `Quantity`        | 該部位（position）達到過的最大方向性數量。              |
| `peak_qty`        | `Quantity`        | `peak_quantity` 的相容別名。                            |
| `avg_px_close`    | `float` 或 `None` | 迄今為止的平均出場價（若有任何數量已平倉）。            |
| `realized_return` | `float`           | 該部位（position）的已實現報酬。                        |
| `realized_pnl`    | `Money` 或 `None` | 已實現損益（PnL）（若有）。                             |
| `unrealized_pnl`  | `Money`           | 由引擎設為零，不是逐日盯市（mark-to-market）計算。        |
| `ts_opened`       | `int`             | 部位（position）開倉時的 UNIX 時間戳（奈秒）。          |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_position_changed(self, event: PositionChanged) -> None:
    self.log.info(
        f"Changed {event.instrument_id} to {event.signed_qty} (realized={event.realized_pnl})",
    )
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派發與成交（fill）到部位（position）的因果鏈。
- [Positions](../../../../docs/concepts/positions.md) — 部位（position）生命週期、聚合與損益（PnL）。
- [Orders](../../../../docs/concepts/orders/) — 其成交（fill）開倉與平倉部位（position）的委託（order）。

## 譯註

- `unrealized_pnl` 的語意陷阱（原文明示）：引擎在此事件上**一律設零**，不是即時估的未實現損益（PnL）——需要未實現數字時向 `Portfolio` 查詢（其內部以標記價格（mark price）計算）。
- 「峰值數量（peak quantity）」已登錄 glossary B 表。
